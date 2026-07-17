import sys
sys.path.append('.')

from prompts import load_school_info, get_system_prompt

print("=== Testing load_school_info ===")
school_info = load_school_info()
print(f"Length: {len(school_info)} chars")
if school_info:
    print("First 300 chars:")
    print(school_info[:300])
    print("\nLast 200 chars:")
    print(school_info[-200:])
else:
    print("ERROR: school_info is empty!")

print("\n=== Testing get_system_prompt ===")
system_prompt = get_system_prompt("新生", school_info)
print(f"Length: {len(system_prompt)} chars")

if "=== 01_新生入学.md ===" in system_prompt:
    print("✓ school info found in system prompt")
else:
    print("✗ school info NOT found in system prompt")

if "你只能根据以下资料回答问题" in system_prompt:
    print("✓ important rule found in system prompt")
else:
    print("✗ important rule NOT found in system prompt")
