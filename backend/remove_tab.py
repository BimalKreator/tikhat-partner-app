
import os

path = r"d:\new office\cuttack\Tikhat-Partner_App\frontend\src\pages\admin\AdminWithdrawals.js"
with open(path, "r", encoding='utf-8') as f:
    lines = f.readlines()

# Pass 1: Remove EmbedActiveUsersTab component
pass1_lines = []
skip = False
for line in lines:
    if "const EmbedActiveUsersTab = () => {" in line:
        skip = True
    
    if "// Component for Withdrawals Tab" in line:
        skip = False

    if not skip:
        pass1_lines.append(line)

# Pass 2: Remove userSettings object from tabs array
final_lines = []
i = 0
while i < len(pass1_lines):
    line = pass1_lines[i]
    
    # Identify the specific tab object line
    if 'id: "userSettings",' in line:
        # Remove opening brace from previous line if it exists
        if final_lines and "{" in final_lines[-1].strip():
            final_lines.pop()
        
        # Skip current line and subsequent lines until closing brace
        while i < len(pass1_lines) and "}" not in pass1_lines[i]:
            i += 1
        
        # Skip the closing brace line
        if i < len(pass1_lines) and "}" in pass1_lines[i]:
            i += 1
            
        continue

    final_lines.append(line)
    i += 1

with open(path, "w", encoding='utf-8') as f:
    f.writelines(final_lines)

print(f"Removed EmbedActiveUsersTab and userSettings tab entry. Total lines: {len(final_lines)}")
