// Copyright (C) 2025-2026 Rizonetech (Pty) Ltd. All rights reserved.
// Licensed under the GNU General Public License v3.0 (GPL-3.0-or-later).

// The libFuzzer entry point for the structured JSONL log audit reader (D01 T02 §1): any bytes are scanned without a
// fault, and Fatal matches never exceed Error matches.
#include "isotone/core/log.h"

#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <string>
#include <string_view>

extern "C" int LLVMFuzzerTestOneInput(const std::uint8_t* data, std::size_t size)
{
    if (data == nullptr)
    {
        return 0;
    }
    std::string input(size, '\0');
    if (size > 0)
    {
        std::memcpy(input.data(), data, size);
    }
    const auto errors = isotone::core::count_jsonl_records_at_or_above(input, isotone::core::LogLevel::Error);
    const auto errors_split = isotone::core::count_jsonl_records_at_or_above(input, isotone::core::LogLevel::Error, 7);
    const auto fatals = isotone::core::count_jsonl_records_at_or_above(input, isotone::core::LogLevel::Fatal);
    if (errors.matched != errors_split.matched || errors.malformed_lines != errors_split.malformed_lines ||
        fatals.matched > errors.matched || fatals.malformed_lines != errors.malformed_lines)
    {
        std::abort();
    }
    return 0;
}
