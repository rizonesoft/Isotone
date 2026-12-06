// Copyright (C) 2025-2026 Rizonetech (Pty) Ltd. All rights reserved.
// Licensed under the GNU General Public License v3.0 (GPL-3.0-or-later).

#include "isotone/core/error.h"
#include "isotone/core/log.h"
#include "temp_folder.h"

#include <atomic>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <gtest/gtest.h>
#include <iterator>
#include <mutex>
#include <regex>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>

namespace
{

using isotone::core::Log;
using isotone::core::LogConfig;
using isotone::core::LogEvent;
using isotone::core::LogField;
using isotone::core::LogLevel;
using isotone::tests::TempFolder;
using namespace std::chrono_literals;

// A clock a test moves by hand, readable from any thread.
class TestClock
{
  public:
    explicit TestClock(std::chrono::system_clock::time_point start) : now_{start.time_since_epoch().count()}
    {
    }
    void set(std::chrono::system_clock::time_point when)
    {
        now_.store(when.time_since_epoch().count());
    }
    [[nodiscard]] std::chrono::system_clock::time_point now() const
    {
        return std::chrono::system_clock::time_point{std::chrono::system_clock::duration{now_.load()}};
    }

  private:
    std::atomic<std::chrono::system_clock::rep> now_;
};

constexpr auto kDay = std::chrono::sys_days{std::chrono::year{2026} / 11 / 13};
const auto kMorning = kDay + 5h + 44min + 35s + 123ms;

LogConfig config_for(const TempFolder& temp, const TestClock& clock)
{
    LogConfig config;
    config.app_name = "TestApp";
    config.folder = temp.path() / "logs";
    config.minimum_level = LogLevel::Information;
    config.outputs.debugger = false;
    config.clock = [&clock] { return clock.now(); };
    return config;
}

std::vector<std::string> lines_of(const std::filesystem::path& file)
{
    std::ifstream input{file, std::ios::binary};
    std::vector<std::string> lines;
    for (std::string line; std::getline(input, line);)
    {
        lines.push_back(line);
    }
    return lines;
}

std::uintmax_t size_of(const std::filesystem::path& file)
{
    std::ifstream input{file, std::ios::binary | std::ios::ate};
    return static_cast<std::uintmax_t>(input.tellg());
}

// What a logs folder holds: its complete records, files over a size, and lines that are not whole records.
struct Survey
{
    std::size_t records = 0;
    std::size_t oversized = 0;
    std::size_t malformed = 0;
};

Survey survey_folder(const std::filesystem::path& folder, std::uintmax_t max_bytes)
{
    Survey survey;
    for (const auto& entry : std::filesystem::directory_iterator{folder})
    {
        survey.oversized += size_of(entry.path()) > max_bytes ? 1U : 0U;
        for (const auto& line : lines_of(entry.path()))
        {
            const bool whole = line.starts_with("{\"time\":") && line.ends_with("}}");
            survey.records += whole ? 1U : 0U;
            survey.malformed += whole ? 0U : 1U;
        }
    }
    return survey;
}

std::set<std::string> names_in(const std::filesystem::path& folder)
{
    std::set<std::string> names;
    for (const auto& entry : std::filesystem::directory_iterator{folder})
    {
        names.insert(entry.path().filename().string());
    }
    return names;
}

TEST(Log, WritesOneJsonLinePerEvent)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    {
        Log log{config_for(temp, clock)};
        log.write(LogLevel::Information, "Saved {path} in {elapsed_ms} ms",
                  {LogField{"path", std::string{"C:\\a \"b\"\n\xC3\xA9"}}, LogField{"elapsed_ms", std::int64_t{12}}});
        log.write(LogLevel::Warning, "Fell back to {device}, {{literal}}",
                  {LogField{"device", std::string{"WARP"}}, LogField{"ok", false}, LogField{"ratio", 0.5}});
        log.write(LogLevel::Error, "Bad text {t}", {LogField{"t", std::string{"\xFF\x01"}}});
        EXPECT_EQ(log.failures(), 0U);
    }
    const auto lines = lines_of(temp.path() / "logs" / "testapp-2026-11-13.log");
    ASSERT_EQ(lines.size(), 3U);
    EXPECT_EQ(lines.at(0),
              "{\"time\":\"2026-11-13T05:44:35.123Z\",\"level\":\"Information\",\"template\":\"Saved {path} "
              "in {elapsed_ms} ms\",\"message\":\"Saved C:\\\\a \\\"b\\\"\\n\xC3\xA9 in 12 ms\",\"fields\":{"
              "\"path\":\"C:\\\\a \\\"b\\\"\\n\xC3\xA9\",\"elapsed_ms\":12}}");
    EXPECT_EQ(lines.at(1),
              "{\"time\":\"2026-11-13T05:44:35.123Z\",\"level\":\"Warning\",\"template\":\"Fell back to "
              "{device}, {{literal}}\",\"message\":\"Fell back to WARP, {literal}\",\"fields\":{\"device\":"
              "\"WARP\",\"ok\":false,\"ratio\":0.5}}");
    EXPECT_EQ(lines.at(2), "{\"time\":\"2026-11-13T05:44:35.123Z\",\"level\":\"Error\",\"template\":\"Bad text {t}\","
                           "\"message\":\"Bad text \xEF\xBF\xBD\\u0001\",\"fields\":{\"t\":\"\xEF\xBF\xBD\\u0001\"}}");
}

TEST(Log, MemoryBufferIsBoundedAndOrdered)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    auto config = config_for(temp, clock);
    config.outputs.file = false;
    config.memory_capacity = 3;
    Log log{std::move(config)};
    for (std::int64_t i = 0; i < 5; ++i)
    {
        log.write(LogLevel::Information, "Event {i}", {LogField{"i", i}});
    }
    const auto recent = log.recent();
    ASSERT_EQ(recent.size(), 3U);
    for (std::size_t k = 0; k < recent.size(); ++k)
    {
        EXPECT_EQ(std::get<std::int64_t>(recent.at(k).fields.at(0).value), static_cast<std::int64_t>(k + 2));
    }
    EXPECT_FALSE(std::filesystem::exists(temp.path() / "logs"));
}

TEST(Log, SafeFromManyThreads)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    constexpr int kThreads = 8;
    constexpr int kEach = 250;
    {
        Log log{config_for(temp, clock)};
        std::vector<std::jthread> threads;
        threads.reserve(kThreads);
        for (int thread_index = 0; thread_index < kThreads; ++thread_index)
        {
            threads.emplace_back([&log, thread_index] {
                for (int i = 0; i < kEach; ++i)
                {
                    log.write(LogLevel::Information, "Thread {t} event {i}",
                              {LogField{"t", std::int64_t{thread_index}}, LogField{"i", std::int64_t{i}}});
                }
            });
        }
    }
    const auto lines = lines_of(temp.path() / "logs" / "testapp-2026-11-13.log");
    ASSERT_EQ(lines.size(), static_cast<std::size_t>(kThreads * kEach));
    const std::regex shape{R"(^\{"time":"[^"]+","level":"Information",.*"fields":\{"t":(\d+),"i":(\d+)\}\}$)"};
    std::set<std::pair<int, int>> seen;
    for (const auto& line : lines)
    {
        std::smatch match;
        ASSERT_TRUE(std::regex_match(line, match, shape)) << line;
        seen.emplace(std::stoi(match.str(1)), std::stoi(match.str(2)));
    }
    EXPECT_EQ(seen.size(), static_cast<std::size_t>(kThreads * kEach));
}

TEST(Log, BelowLevelIsDropped)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    Log log{config_for(temp, clock)};
    log.write(LogLevel::Debug, "Developer detail");
    log.write(LogLevel::Verbose, "Inner loop");
    EXPECT_TRUE(log.recent().empty());
    EXPECT_FALSE(std::filesystem::exists(temp.path() / "logs"));
}

TEST(Log, ReopenAppends)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    {
        Log first{config_for(temp, clock)};
        first.write(LogLevel::Information, "First run");
    }
    {
        Log second{config_for(temp, clock)};
        second.write(LogLevel::Information, "Second run");
    }
    const auto lines = lines_of(temp.path() / "logs" / "testapp-2026-11-13.log");
    ASSERT_EQ(lines.size(), 2U);
    EXPECT_NE(lines.at(0).find("First run"), std::string::npos);
    EXPECT_NE(lines.at(1).find("Second run"), std::string::npos);
}

TEST(Log, DateChangeStartsNewFile)
{
    const TempFolder temp;
    TestClock clock{kDay + 23h + 59min + 59s + 999ms};
    Log log{config_for(temp, clock)};
    log.write(LogLevel::Information, "Before midnight");
    clock.set(kDay + std::chrono::days{1});
    log.write(LogLevel::Information, "After midnight");
    EXPECT_EQ(names_in(temp.path() / "logs"),
              (std::set<std::string>{"testapp-2026-11-13.log", "testapp-2026-11-14.log"}));
    EXPECT_EQ(lines_of(temp.path() / "logs" / "testapp-2026-11-14.log").size(), 1U);
}

TEST(Log, SizeLimitStartsNewPart)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    auto config = config_for(temp, clock);
    config.max_file_bytes = 300;
    Log log{std::move(config)};
    for (std::int64_t i = 0; i < 7; ++i)
    {
        log.write(LogLevel::Information, "Event number {i} with some padding text", {LogField{"i", i}});
    }
    const auto names = names_in(temp.path() / "logs");
    EXPECT_TRUE(names.contains("testapp-2026-11-13.log"));
    EXPECT_TRUE(names.contains("testapp-2026-11-13.1.log"));
    const auto survey = survey_folder(temp.path() / "logs", 300);
    EXPECT_EQ(survey.records, 7U);
    EXPECT_EQ(survey.oversized, 0U);
    EXPECT_EQ(survey.malformed, 0U);
}

TEST(Log, OversizedEventIsReplaced)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    auto config = config_for(temp, clock);
    config.max_file_bytes = 600;
    Log log{std::move(config)};
    log.write(LogLevel::Information, "Imported {text}", {LogField{"text", std::string(2000, 'x')}});
    log.write(LogLevel::Information, "Small");
    EXPECT_EQ(log.failures(), 0U);
    const auto recent = log.recent();
    ASSERT_EQ(recent.size(), 2U);
    EXPECT_EQ(std::get<std::string>(recent.front().fields.at(0).value).size(), 2000U);
    const auto survey = survey_folder(temp.path() / "logs", 600);
    EXPECT_EQ(survey.records, 2U);
    EXPECT_EQ(survey.oversized, 0U);
    const auto first = lines_of(temp.path() / "logs" / "testapp-2026-11-13.log").at(0);
    EXPECT_TRUE(first.contains("exceeded the 600-byte file limit")) << first;
    EXPECT_TRUE(first.contains("Imported {text}")) << first;
}

TEST(Log, KeepsNewestSevenFiles)
{
    const TempFolder temp;
    TestClock clock{kMorning};
    Log log{config_for(temp, clock)};
    for (int day_index = 0; day_index < 9; ++day_index)
    {
        clock.set(kMorning + std::chrono::days{day_index});
        log.write(LogLevel::Information, "Day {d}", {LogField{"d", std::int64_t{day_index}}});
    }
    const auto names = names_in(temp.path() / "logs");
    EXPECT_EQ(names.size(), 7U);
    EXPECT_FALSE(names.contains("testapp-2026-11-13.log"));
    EXPECT_FALSE(names.contains("testapp-2026-11-14.log"));
    EXPECT_TRUE(names.contains("testapp-2026-11-15.log"));
    EXPECT_TRUE(names.contains("testapp-2026-11-21.log"));
    EXPECT_EQ(log.failures(), 0U);
}

// Writes one event with the outputs given and reports where it went.
struct Delivery
{
    std::vector<std::wstring> debugger;
    std::size_t memory = 0;
    bool file = false;
};

Delivery deliver(const TempFolder& temp, const TestClock& clock, isotone::core::LogOutputs outputs)
{
    Delivery delivery;
    auto config = config_for(temp, clock);
    config.outputs = outputs;
    config.debugger_writer = [&delivery](std::wstring_view line) { delivery.debugger.emplace_back(line); };
    {
        Log log{config};
        log.write(LogLevel::Information, "Delivered");
        delivery.memory = log.recent().size();
    }
    delivery.file = std::filesystem::exists(temp.path() / "logs" / "testapp-2026-11-13.log");
    return delivery;
}

TEST(Log, OnlyEnabledOutputsReceive)
{
    const TestClock clock{kMorning};
    {
        const TempFolder temp;
        const auto only_debugger = deliver(temp, clock, {.file = false, .memory = false, .debugger = true});
        ASSERT_EQ(only_debugger.debugger.size(), 1U);
        EXPECT_TRUE(only_debugger.debugger.front().ends_with(L"\"fields\":{}}\n"));
        EXPECT_EQ(only_debugger.memory, 0U);
        EXPECT_FALSE(only_debugger.file);
    }
    {
        const TempFolder temp;
        const auto no_debugger = deliver(temp, clock, {.file = true, .memory = true, .debugger = false});
        EXPECT_TRUE(no_debugger.debugger.empty());
        EXPECT_EQ(no_debugger.memory, 1U);
        EXPECT_TRUE(no_debugger.file);
    }
}

TEST(Log, UnwritableFolderKeepsMemoryAndCounts)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    auto config = config_for(temp, clock);
    config.folder = temp.path() / "a-file";
    std::ofstream{config.folder} << "x";
    Log log{std::move(config)};
    log.write(LogLevel::Information, "Nowhere to go");
    log.write(LogLevel::Error, "Still nowhere");
    EXPECT_EQ(log.failures(), 2U);
    EXPECT_EQ(log.recent().size(), 2U);
}

// Writes half the bytes and fails the first time, then writes whole lines.
bool torn_once(bool& failed_once, void* file, std::string_view bytes)
{
    const std::string copy{bytes};
    DWORD written = 0;
    const auto count = static_cast<DWORD>(failed_once ? copy.size() : copy.size() / 2);
    const bool wrote = WriteFile(file, copy.c_str(), count, &written, nullptr) != FALSE && written == count;
    const bool first = !failed_once;
    failed_once = true;
    return wrote && !first;
}

TEST(Log, PartialWriteLeavesLaterRecordsReadable)
{
    const TempFolder temp;
    const TestClock clock{kMorning};
    auto config = config_for(temp, clock);
    bool failed_once = false;
    config.file_writer = [&failed_once](void* file, std::string_view bytes) {
        return torn_once(failed_once, file, bytes);
    };
    Log log{std::move(config)};
    log.write(LogLevel::Information, "Torn {n}", {LogField{"n", std::int64_t{1}}});
    log.write(LogLevel::Information, "Whole {n}", {LogField{"n", std::int64_t{2}}});
    log.write(LogLevel::Information, "Whole {n}", {LogField{"n", std::int64_t{3}}});
    EXPECT_EQ(log.failures(), 1U);
    const auto recent = log.recent();
    ASSERT_EQ(recent.size(), 3U);
    const auto lines = lines_of(temp.path() / "logs" / "testapp-2026-11-13.log");
    ASSERT_EQ(lines.size(), 3U);
    EXPECT_FALSE(lines.at(0).ends_with("}}")) << "the torn record is a fragment";
    EXPECT_EQ(lines.at(1), Log::to_json_line(recent.at(1)));
    EXPECT_EQ(lines.at(2), Log::to_json_line(recent.at(2)));
}

TEST(Log, CountsStructuredErrorAndFatalRecords)
{
    using isotone::core::count_day_log_records_at_or_above;
    using isotone::core::count_log_records_at_or_above;
    using isotone::core::Error;

    const TempFolder temp;
    const TestClock clock{kMorning};
    const auto log_file = temp.path() / "logs" / "testapp-2026-11-13.log";

    // Clean empty file returns matched == 0, malformed_lines == 0 (ok() == true).
    std::filesystem::create_directories(temp.path() / "logs");
    {
        std::ofstream empty{log_file, std::ios::binary};
    }
    const auto empty_audit = count_log_records_at_or_above(log_file, LogLevel::Error);
    EXPECT_TRUE(empty_audit.ok());
    EXPECT_EQ(empty_audit.matched, 0U);
    EXPECT_EQ(empty_audit.malformed_lines, 0U);

    // Unreadable / missing file throws Error rather than reporting a clean zero.
    EXPECT_THROW((void)count_log_records_at_or_above(temp.path() / "logs" / "missing.log", LogLevel::Error), Error);

    // Exact severity counting from both in-memory ring buffer and persisted disk file,
    // including a lower-severity event whose message and fields contain nested "level":"Error"/"Fatal" text.
    {
        Log log{config_for(temp, clock)};
        log.write(LogLevel::Information, R"(Ignored nested "level":"Error" and {level})",
                  {LogField{"level", std::string{"Fatal"}}});
        log.write(LogLevel::Warning, "Just a warning");
        EXPECT_EQ(count_log_records_at_or_above(log, LogLevel::Error), 0U);
        const auto before_disk = count_log_records_at_or_above(log_file, LogLevel::Error);
        EXPECT_TRUE(before_disk.ok());
        EXPECT_EQ(before_disk.matched, 0U);

        log.write(LogLevel::Error, "Injected error");
        EXPECT_EQ(count_log_records_at_or_above(log, LogLevel::Error), 1U);
        EXPECT_EQ(count_log_records_at_or_above(log, LogLevel::Fatal), 0U);
        const auto after_error_disk = count_log_records_at_or_above(log_file, LogLevel::Error);
        EXPECT_TRUE(after_error_disk.ok());
        EXPECT_EQ(after_error_disk.matched, 1U);

        log.write(LogLevel::Fatal, "Injected fatal");
        EXPECT_EQ(count_log_records_at_or_above(log, LogLevel::Error), 2U);
        EXPECT_EQ(count_log_records_at_or_above(log, LogLevel::Fatal), 1U);
        const auto after_fatal_disk = count_log_records_at_or_above(log_file, LogLevel::Error);
        EXPECT_TRUE(after_fatal_disk.ok());
        EXPECT_EQ(after_fatal_disk.matched, 2U);
        const auto fatal_only_disk = count_log_records_at_or_above(log_file, LogLevel::Fatal);
        EXPECT_TRUE(fatal_only_disk.ok());
        EXPECT_EQ(fatal_only_disk.matched, 1U);
    }

    // Torn/partial JSON record followed by a valid Error reports malformed_lines == 1 AND matched == 1 (!ok()).
    {
        const TempFolder torn_temp;
        auto config = config_for(torn_temp, clock);
        bool failed_once = false;
        config.file_writer = [&failed_once](void* file, std::string_view bytes) {
            return torn_once(failed_once, file, bytes);
        };
        Log log{std::move(config)};
        log.write(LogLevel::Information, "Torn record");
        log.write(LogLevel::Error, "Valid error after torn record");
        const auto torn_audit =
            count_log_records_at_or_above(torn_temp.path() / "logs" / "testapp-2026-11-13.log", LogLevel::Error);
        EXPECT_FALSE(torn_audit.ok());
        EXPECT_EQ(torn_audit.malformed_lines, 1U);
        EXPECT_EQ(torn_audit.matched, 1U);
    }

    // Daily audit aggregates across all rotated parts for the same app and date.
    {
        const TempFolder rot_temp;
        {
            auto config = config_for(rot_temp, clock);
            config.max_file_bytes = 300;
            Log log{std::move(config)};
            log.write(LogLevel::Error, "Error in first part {p}", {LogField{"p", std::string(40, 'a')}});
            log.write(LogLevel::Error, "Error in rotated second part");
        }
        const auto part0 = rot_temp.path() / "logs" / "testapp-2026-11-13.log";
        const auto part1 = rot_temp.path() / "logs" / "testapp-2026-11-13.1.log";
        ASSERT_TRUE(std::filesystem::exists(part0));
        ASSERT_TRUE(std::filesystem::exists(part1));
        EXPECT_EQ(count_log_records_at_or_above(part0, LogLevel::Error).matched, 1U);
        EXPECT_EQ(count_log_records_at_or_above(part1, LogLevel::Error).matched, 1U);
        const auto daily =
            count_day_log_records_at_or_above(rot_temp.path() / "logs", "TestApp", kDay, LogLevel::Error);
        EXPECT_TRUE(daily.ok());
        EXPECT_EQ(daily.matched, 2U);

        // Fail-closed daily audit + Win32 ERROR_SHARING_VIOLATION preservation: holding an exclusive handle on a
        // matching part causes both single-file and daily audits to throw Error with ERROR_SHARING_VIOLATION.
        HANDLE locked = CreateFileW(part1.c_str(), GENERIC_READ | GENERIC_WRITE, 0, nullptr, OPEN_EXISTING,
                                    FILE_ATTRIBUTE_NORMAL, nullptr);
        ASSERT_NE(locked, INVALID_HANDLE_VALUE);
        auto check_sharing_violation = [](auto&& action) {
            try
            {
                action();
                ADD_FAILURE() << "expected Error with ERROR_SHARING_VIOLATION";
            }
            catch (const Error& err)
            {
                EXPECT_EQ(err.code(), static_cast<std::uint32_t>(ERROR_SHARING_VIOLATION));
            }
        };
        check_sharing_violation([&] { (void)count_log_records_at_or_above(part1, LogLevel::Error); });
        check_sharing_violation([&] {
            (void)count_day_log_records_at_or_above(rot_temp.path() / "logs", "TestApp", kDay, LogLevel::Error);
        });
        CloseHandle(locked);

        // Fail-closed directory-entry status error propagation: a per-entry is_regular_file(ec) failure on either
        // the first or last matching part must propagate as Error instead of being cleared by it.increment(error).
        auto check_entry_error = [&](const std::filesystem::path& failing_part) {
            isotone::core::LogAuditSeams seams;
            seams.is_regular_file = [&](const std::filesystem::directory_entry& entry, std::error_code& entry_error) {
                if (entry.path() == failing_part)
                {
                    entry_error = std::error_code{ERROR_ACCESS_DENIED, std::system_category()};
                    return false;
                }
                return entry.is_regular_file(entry_error);
            };
            try
            {
                (void)count_day_log_records_at_or_above(rot_temp.path() / "logs", "TestApp", kDay, LogLevel::Error,
                                                        seams);
                ADD_FAILURE() << "expected Error with ERROR_ACCESS_DENIED for " << failing_part.string();
            }
            catch (const Error& err)
            {
                EXPECT_EQ(err.code(), static_cast<std::uint32_t>(ERROR_ACCESS_DENIED));
            }
        };
        check_entry_error(part0);
        check_entry_error(part1);
    }

    // Direct JSONL string inspection works unambiguously on std::string from Log::to_json_line,
    // and chunk-split oversized-line recovery yields 1 malformed line + 1 valid Error match.
    {
        const LogEvent event{.time = std::chrono::floor<std::chrono::milliseconds>(kMorning),
                             .level = LogLevel::Error,
                             .message_template = "Direct",
                             .fields = {}};
        const std::string valid_error = Log::to_json_line(event);
        const auto direct = isotone::core::count_jsonl_records_at_or_above(valid_error, LogLevel::Error);
        EXPECT_TRUE(direct.ok());
        EXPECT_EQ(direct.matched, 1U);

        std::string oversized_then_error(isotone::core::kLogAuditMaxLineBytes + 32, 'x');
        oversized_then_error.push_back('\n');
        oversized_then_error += valid_error;
        oversized_then_error.push_back('\n');
        const auto split_audit =
            isotone::core::count_jsonl_records_at_or_above(oversized_then_error, LogLevel::Error, 4096);
        EXPECT_FALSE(split_audit.ok());
        EXPECT_EQ(split_audit.malformed_lines, 1U);
        EXPECT_EQ(split_audit.matched, 1U);
    }
}

} // namespace
