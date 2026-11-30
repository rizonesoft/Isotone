# The MSVC STL hardening negative probe (D00 T05 §12): passes only when the out-of-span read fast-fails with 0xC0000409.
isotone_add_hardening_probe(hardening_probe hardening_probe_test.cpp)
