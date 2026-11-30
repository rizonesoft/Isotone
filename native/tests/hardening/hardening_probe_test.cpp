// MSVC STL hardening probe (D00 T05 §12): takes a short std::span<int> over a larger live array and reads six elements
// past the span's end (still inside the live array). Under _MSVC_STL_HARDENING=1, std::span::operator[] traps with
// fast-fail 0xC0000409. Without hardening, the read stays within the live array, prints the unchecked-read marker, and
// exits 0, which RunHardeningProbe.cmake rejects.
#include <array>
#include <cstddef>
#include <cstdio>
#include <numeric>
#include <span>

int main()
{
    std::array<int, 16> storage{};
    std::ranges::iota(storage, 1);

    const std::span<int> view(storage.data(), 4);
    // volatile index so the optimizer cannot fold or eliminate the out-of-span access.
    const volatile std::size_t offset = 6;
    const std::size_t index = view.size() + offset;
    // NOLINTNEXTLINE(cppcoreguidelines-pro-bounds-avoid-unchecked-container-access): intentional probe (D00 T05 §12)
    const int value = view[index];

    std::puts(value == 11 ? "hardening_probe: unchecked read completed (index=10, value=11)"
                          : "hardening_probe: unchecked read completed");
    return 0;
}
