# The fuzz target for the structured JSONL log audit reader of isotone::core (D01 T02 §1).
isotone_add_fuzz_target(
  log_jsonl
  SOURCES log_jsonl_fuzz.cpp
  LIBRARIES isotone::core)
