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
    const std::string_view view{input};
    const auto errors = isotone::core::count_log_records_at_or_above(view, isotone::core::LogLevel::Error);
    const auto fatals = isotone::core::count_log_records_at_or_above(view, isotone::core::LogLevel::Fatal);
    if (fatals.matched > errors.matched || fatals.malformed_lines != errors.malformed_lines)
    {
        std::abort();
    }
    return 0;
}
