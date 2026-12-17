
import os
import requests
import json
import sys
import time
import re
import subprocess

# API key is loaded securely from environment
API_KEY = os.environ.get("NVIDIA_API_KEY")

if not API_KEY:
    print("❌ NVIDIA_API_KEY not found!")
    print("Set it using: export NVIDIA_API_KEY='your_api_key'")
    sys.exit(1)

URL = "https://integrate.api.nvidia.com/v1/chat/completions"

def clear_screen():
    os.system('clear' if os.name != 'nt' else 'cls')

def banner():
    print("\033[1;36m" + "="*70)
    print("  🤖 NVIDIA SMART AI v12.0 — Create ANYTHING (Text, Code, SVG)")
    print("  Powered by Meta Llama 3.1 70B Instruct")
    print("="*70 + "\033[0m")
    print("\033[1;33m📌 Commands: create, run, edit, find, install, setup")
    print("📂  Current Dir: " + os.getcwd())
    print("-"*70 + "\n")

def ask_ai_for_content(prompt_description, file_type="py"):
    """Ask NVIDIA AI to generate content for any file type"""
    print("🧠 AI is generating content...")
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    lang_map = {
        'py': 'Python', 'sh': 'Bash', 'js': 'JavaScript', 'html': 'HTML',
        'css': 'CSS', 'json': 'JSON', 'xml': 'XML', 'yml': 'YAML',
        'yaml': 'YAML', 'toml': 'TOML', 'md': 'Markdown', 'txt': 'Plain text',
        'rs': 'Rust', 'go': 'Go', 'c': 'C', 'cpp': 'C++',
        'java': 'Java', 'php': 'PHP', 'rb': 'Ruby', 'pl': 'Perl',
        'lua': 'Lua', 'swift': 'Swift', 'kt': 'Kotlin', 'scala': 'Scala',
        'svg': 'SVG (Scalable Vector Graphics)',
    }
    language = lang_map.get(file_type, 'Plain text')

    # Special handling for SVG images
    if file_type == 'svg':
        system_prompt = f"""You are a vector artist. Generate ONLY SVG code for this image description.

Description: {prompt_description}

Rules:
- Output ONLY raw SVG code, no explanations, no markdown.
- Use gradients, shadows, and details for realistic feel.
- Make it visually stunning and detailed.
- Include proper viewBox and dimensions (800x600 recommended).
- Use defs for gradients, filters for effects.

SVG Code:"""
    else:
        system_prompt = f"""You are a coding assistant. Generate ONLY the content for a {language} file based on this description.

Description: {prompt_description}

Rules:
- Output ONLY the raw content, no explanations, no markdown.
- For code files, include proper shebang if needed.
- Include error handling where appropriate.
- Keep code simple and working.

Content:"""

    payload = {
        "model": "meta/llama-3.1-70b-instruct",
        "messages": [
            {"role": "system", "content": f"You are a helpful assistant specializing in {language}."},
            {"role": "user", "content": system_prompt}
        ],
        "max_tokens": 2000,
        "temperature": 0.3
    }

    try:
        resp = requests.post(URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"].strip()
        content = re.sub(r'^```\w*\n', '', content)
        content = re.sub(r'\n```$', '', content)
        return content
    except Exception as e:
        print(f"❌ Content generation failed: {e}")
        return None

def ask_ai_for_fix(error_msg, command):
    print("\n🧠 AI is analyzing the error...")
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    prompt = f"""You are a Linux/terminal expert. Analyze this error and provide ONLY the fix command.

Command run: {command}
Error output: {error_msg}

Requirements:
- If package missing → give install command
- If permission denied → give sudo command or chmod command
- If dependency issue → give fix command
- If network error → give retry or alternative command
- If file not found → give alternative path

Respond with ONLY the command to fix it. No explanations. Just the command.
Example: 'apt install git -y' or 'sudo apt update' or 'chmod +x file'

Fix command:"""

    payload = {
        "model": "meta/llama-3.1-70b-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 150,
        "temperature": 0.1
    }

    try:
        resp = requests.post(URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        fix_cmd = data["choices"][0]["message"]["content"].strip()
        fix_cmd = fix_cmd.strip('`"\'')
        if fix_cmd.startswith("fix:") or fix_cmd.startswith("Fix:"):
            fix_cmd = fix_cmd[4:].strip()
        return fix_cmd
    except Exception as e:
        print(f"⚠️ AI analysis failed: {e}")
        return None

def search_web_for_fix(error_msg):
    error_lower = error_msg.lower()
    fixes = []

    if "command not found" in error_lower:
        match = re.search(r"([a-zA-Z0-9\-_]+): command not found", error_lower)
        if match:
            cmd = match.group(1)
            pkg_map = {
                'git': 'git', 'python': 'python3', 'pip': 'python3-pip',
                'node': 'nodejs', 'npm': 'nodejs', 'java': 'default-jdk',
                'gcc': 'gcc', 'g++': 'g++', 'make': 'make', 'cmake': 'cmake',
                'cargo': 'cargo', 'rustc': 'rustc', 'curl': 'curl',
                'wget': 'wget', 'unzip': 'unzip', 'tar': 'tar',
                'docker': 'docker.io',
            }
            pkg = pkg_map.get(cmd, cmd)
            fixes.append(f"apt install {pkg} -y")

    if "permission denied" in error_lower:
        fixes.append("sudo " + error_msg.split('\n')[0] if error_msg else "sudo")
        fixes.append("chmod +x " + (error_msg.split()[-1] if error_msg else ""))

    if "unable to locate package" in error_lower:
        fixes.append("apt update && apt upgrade -y")
        match = re.search(r"unable to locate package ([a-zA-Z0-9\-_]+)", error_lower)
        if match:
            pkg = match.group(1)
            fixes.append(f"apt install {pkg} -y")

    if "connection refused" in error_lower or "network is unreachable" in error_lower:
        fixes.append("ping -c 4 google.com  # Check internet first")

    if "git clone" in error_lower and "not found" in error_lower:
        fixes.append("apt install git -y")

    if "pip" in error_lower and "not found" in error_lower:
        fixes.append("apt install python3-pip -y")

    return fixes

def run_with_ai_fix(cmd, description, max_fix_attempts=5):
    attempt = 0
    last_error = ""

    while attempt < max_fix_attempts:
        attempt += 1
        print(f"\n🔄 Attempt {attempt}/{max_fix_attempts}: {description}")
        print(f"⚡ Running: {cmd}")

        process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate()
        exit_code = process.returncode

        if exit_code == 0:
            print("✅ Success!")
            return True

        error_msg = stderr + stdout
        last_error = error_msg
        print(f"❌ Failed (exit code {exit_code})")
        print(f"📝 Error: {error_msg[:300]}...")

        ai_fix = ask_ai_for_fix(error_msg, cmd)
        if ai_fix and len(ai_fix) > 2:
            print(f"🧠 AI suggests: {ai_fix}")
            confirm = input("Apply this fix? (y/n): ").lower()
            if confirm == 'y':
                print(f"🔧 Applying fix: {ai_fix}")
                fix_process = subprocess.Popen(ai_fix, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                fix_out, fix_err = fix_process.communicate()
                if fix_process.returncode == 0:
                    print("✅ Fix applied successfully!")
                    continue
                else:
                    print(f"❌ Fix failed: {fix_err[:100]}")

        manual_fixes = search_web_for_fix(error_msg)
        if manual_fixes:
            for fix in manual_fixes:
                print(f"🔍 Found potential fix: {fix}")
                confirm = input("Apply this fix? (y/n): ").lower()
                if confirm == 'y':
                    print(f"🔧 Applying fix: {fix}")
                    fix_process = subprocess.Popen(fix, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    fix_out, fix_err = fix_process.communicate()
                    if fix_process.returncode == 0:
                        print("✅ Fix applied successfully!")
                        break
                    else:
                        print(f"❌ Fix failed: {fix_err[:100]}")

        print("\n💡 No automatic fix found. You can:")
        print("1. Enter a manual fix command")
        print("2. Skip to continue without fixing")
        print("3. Abort")
        choice = input("Your choice (1/2/3): ").strip()
        if choice == '1':
            manual_cmd = input("Enter fix command: ").strip()
            if manual_cmd:
                print(f"🔧 Applying: {manual_cmd}")
                os.system(manual_cmd)
                continue
        elif choice == '2':
            print("⏭️ Skipping...")
            return False
        elif choice == '3':
            print("❌ Aborted by user.")
            return False

    print(f"\n❌ All {max_fix_attempts} attempts failed. Last error:")
    print(last_error[:500] + "..." if len(last_error) > 500 else last_error)
    return False

def detect_command(text):
    text_lower = text.lower().strip()

    # ---------- CREATE ANY FILE (including SVG images) ----------
    if text_lower.startswith("create ") or text_lower.startswith("make ") or text_lower.startswith("generate "):
        match = re.search(r'(?:create|make|generate)\s+([a-zA-Z0-9\-_./]+)\s+(?:that\s+)?(.+)', text_lower)
        if match:
            filename = match.group(1)
            description = match.group(2).strip()

            # If no description, ask user
            if not description or description == "":
                print("📝 Please describe what content you want in the file.")
                description = input("Description: ")

            # Determine file type from extension
            if '.' in filename:
                file_type = filename.split('.')[-1]
            else:
                print(f"📝 No extension detected. What type of file? (py, sh, txt, html, svg, js, etc.)")
                file_type = input("File type: ").strip() or 'txt'
                filename = f"{filename}.{file_type}"
                print(f"📁 File will be saved as: {filename}")

            # Generate content
            content = ask_ai_for_content(description, file_type)
            if content:
                with open(filename, 'w') as f:
                    f.write(content)
                print(f"✅ File created: {filename}")

                # If SVG, tell user how to view
                if file_type == 'svg':
                    print(f"🖼️  SVG image created! Open it with: firefox {filename}")
                    return f"echo 'Created SVG: {filename}'", f"Created SVG image: {filename}"

                # If executable file, chmod +x
                if file_type in ['sh', 'py', 'pl', 'rb', 'js', 'go', 'rs', 'c', 'cpp', 'java', 'php']:
                    os.chmod(filename, 0o755)
                    print(f"🔧 Made executable: {filename}")

                # Ask user if they want to run it
                if file_type in ['sh', 'py', 'pl', 'rb', 'js', 'go', 'rs', 'c', 'cpp', 'java', 'php']:
                    run_choice = input("🚀 Run this file now? (y/n): ").lower()
                    if run_choice == 'y':
                        if file_type == 'sh':
                            run_cmd = f"bash {filename}"
                        elif file_type == 'py':
                            run_cmd = f"python {filename}"
                        elif file_type == 'js':
                            run_cmd = f"node {filename}"
                        elif file_type == 'pl':
                            run_cmd = f"perl {filename}"
                        elif file_type == 'rb':
                            run_cmd = f"ruby {filename}"
                        elif file_type == 'go':
                            run_cmd = f"go run {filename}"
                        elif file_type == 'rs':
                            run_cmd = f"rustc {filename} && ./{filename}"
                        elif file_type == 'c' or file_type == 'cpp':
                            run_cmd = f"gcc {filename} -o {filename}.out && ./{filename}.out"
                        elif file_type == 'java':
                            class_name = filename.replace('.java', '')
                            run_cmd = f"javac {filename} && java {class_name}"
                        elif file_type == 'php':
                            run_cmd = f"php {filename}"
                        else:
                            run_cmd = f"./{filename}"

                        print(f"\n🚀 Running: {run_cmd}")
                        run_with_ai_fix(run_cmd, f"Running {filename}", max_fix_attempts=3)

                return f"echo 'Created {filename}'", f"Created {filename}"
            else:
                return "echo 'Failed to generate content'", "Failed to create file"
        else:
            print("📝 What do you want to create? Describe the file and content.")
            print("Example: create script.py that prints hello world")
            print("Example: create nature.svg that shows mountains and sunset")
            return "echo 'Describe what to create'", "Missing description"

    # ---------- RUN ANY FILE ----------
    if text_lower.startswith("run "):
        match = re.search(r'run\s+([a-zA-Z0-9\-_./]+)', text_lower)
        if match:
            filename = match.group(1)
            if filename.endswith('.sh'):
                run_cmd = f"bash {filename}"
            elif filename.endswith('.py'):
                run_cmd = f"python {filename}"
            elif filename.endswith('.js'):
                run_cmd = f"node {filename}"
            elif filename.endswith('.pl'):
                run_cmd = f"perl {filename}"
            elif filename.endswith('.rb'):
                run_cmd = f"ruby {filename}"
            elif filename.endswith('.go'):
                run_cmd = f"go run {filename}"
            elif filename.endswith('.rs'):
                run_cmd = f"rustc {filename} && ./{filename}"
            elif filename.endswith('.c') or filename.endswith('.cpp'):
                run_cmd = f"gcc {filename} -o {filename}.out && ./{filename}.out"
            elif filename.endswith('.java'):
                class_name = filename.replace('.java', '')
                run_cmd = f"javac {filename} && java {class_name}"
            elif filename.endswith('.php'):
                run_cmd = f"php {filename}"
            elif filename.endswith('.svg'):
                run_cmd = f"firefox {filename}"
                print(f"🖼️  Opening SVG in browser: {filename}")
            else:
                run_cmd = f"./{filename}"

            print(f"\n🚀 Running: {run_cmd}")
            return run_cmd, f"Running {filename}"
        else:
            return None, None

    # ---------- SEARCH / FIND ----------
    if "find" in text_lower or "search" in text_lower or "locate" in text_lower:
        match = re.search(r'(?:find|search|locate)\s+([a-zA-Z0-9\-_./]+)', text_lower)
        if match:
            target = match.group(1)
            return f"find / -name {target} 2>/dev/null | head -20", f"Searching for {target}"
        return "find / -type f -name '*.txt' 2>/dev/null | head -20", "Searching for text files"

    # ---------- NAVIGATION ----------
    if "go to" in text_lower or "cd " in text_lower:
        match = re.search(r'(?:go to|cd)\s+(.+)', text_lower)
        if match:
            target = match.group(1).strip()
            if target == "home" or target == "~":
                target = os.path.expanduser("~")
            elif target == "downloads":
                target = os.path.expanduser("~/Downloads")
            elif target == "desktop":
                target = os.path.expanduser("~/Desktop")
            elif target == "storage":
                target = os.path.expanduser("~/storage")
            try:
                os.chdir(target)
                return f"cd {target}", f"Changed directory to {target}"
            except Exception as e:
                return f"echo 'Error: {e}'", f"Failed to change directory"

    # ---------- DOWNLOAD TOOL ----------
    if "download" in text_lower or "get" in text_lower:
        repo_match = re.search(r'(?:download|get)\s+([a-zA-Z0-9\-_]+)', text_lower)
        if repo_match:
            tool = repo_match.group(1)
            kali_tools = {
                't-bomber': 'https://github.com/terminator/t-bomber',
                'nmap': 'nmap',
                'sqlmap': 'sqlmap',
                'hydra': 'hydra',
                'john': 'john',
                'aircrack': 'aircrack-ng',
                'metasploit': 'metasploit-framework',
                'burp': 'burpsuite',
                'wireshark': 'wireshark',
            }
            if tool in kali_tools:
                pkg_or_repo = kali_tools[tool]
                if pkg_or_repo.startswith('http'):
                    return f"git clone {pkg_or_repo}", f"Cloning {tool}"
                else:
                    return f"apt install {pkg_or_repo} -y", f"Installing {tool}"
            else:
                return f"git clone https://github.com/{tool}/{tool}.git || apt install {tool} -y", f"Downloading/Installing {tool}"

    # ---------- RUN TOOL ----------
    if "run" in text_lower and "run:" not in text_lower:
        match = re.search(r'(?:run|execute|start|launch)\s+([a-zA-Z0-9\-_./]+)', text_lower)
        if match:
            tool = match.group(1)
            if tool.endswith('.sh'):
                return f"bash {tool}", f"Running {tool}"
            elif tool.endswith('.py'):
                return f"python {tool}", f"Running {tool}"
            else:
                kali_cmds = {
                    'nmap': 'nmap -h',
                    'sqlmap': 'sqlmap --help',
                    'hydra': 'hydra -h',
                    'john': 'john --help',
                    'aircrack': 'aircrack-ng --help',
                    'metasploit': 'msfconsole',
                    'burp': 'burpsuite',
                    'wireshark': 'wireshark',
                }
                if tool in kali_cmds:
                    return kali_cmds[tool], f"Running {tool}"
                return f"./{tool} || {tool} --help", f"Running {tool}"

    # ---------- EXTRACT ----------
    extract_match = re.search(r'(?:extract|unzip|untar|unarchive)\s+([a-zA-Z0-9\-_./]+)', text_lower)
    if extract_match:
        filename = extract_match.group(1)
        if filename.endswith('.zip'):
            return f"unzip {filename}", f"Extracting {filename}"
        elif filename.endswith('.tar.gz') or filename.endswith('.tgz'):
            return f"tar -xzf {filename}", f"Extracting {filename}"
        elif filename.endswith('.tar.bz2'):
            return f"tar -xjf {filename}", f"Extracting {filename}"
        elif filename.endswith('.tar.xz'):
            return f"tar -xJf {filename}", f"Extracting {filename}"
        elif filename.endswith('.tar'):
            return f"tar -xf {filename}", f"Extracting {filename}"
        else:
            return None, None

    # ---------- EDIT ----------
    edit_match = re.search(r'(?:edit|open|nano)\s+([a-zA-Z0-9\-_./]+)', text_lower)
    if edit_match:
        filename = edit_match.group(1)
        return f"nano {filename}", f"Editing {filename}"

    # ---------- CLEAR ----------
    if text_lower == "clear" or text_lower == "cls":
        clear_screen()
        return "clear", "Screen cleared"

    # ---------- PERMISSION ----------
    if "give permission" in text_lower or "chmod" in text_lower or "make executable" in text_lower or "add permission" in text_lower:
        match = re.search(r'(?:give|change|set|add).*(?:permission|perm|access|chmod|executable).*(?:to|for)\s+([a-zA-Z0-9\-_./]+)', text_lower)
        if match:
            filename = match.group(1)
            return f"chmod +x {filename}", f"Giving execute permission to {filename}"
        match = re.search(r'chmod\s+(\d+)\s+([a-zA-Z0-9\-_./]+)', text_lower)
        if match:
            perm = match.group(1)
            filename = match.group(2)
            return f"chmod {perm} {filename}", f"Setting permission {perm} to {filename}"
        return "chmod +x tor", "Giving execute permission to tor"

    # ---------- GITHUB CLONE ----------
    github_match = re.search(r'(?:clone|download|get)\s+(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9\-_]+/[a-zA-Z0-9\-_]+)(?:\.git)?', text_lower)
    if github_match:
        repo = github_match.group(1)
        return f"git clone https://github.com/{repo}.git", f"Cloning {repo}"

    short_match = re.search(r'(?:clone|download|get)\s+([a-zA-Z0-9\-_]+/[a-zA-Z0-9\-_]+)(?:\s|$)', text_lower)
    if short_match and 'github' not in text_lower:
        repo = short_match.group(1)
        return f"git clone https://github.com/{repo}.git", f"Cloning {repo}"

    # ---------- URL DOWNLOAD ----------
    url_match = re.search(r'(?:download|get)\s+(https?://\S+)', text_lower)
    if url_match:
        url = url_match.group(1)
        filename = url.split('/')[-1]
        return f"wget {url} -O {filename}", f"Downloading {filename}"

    # ---------- INSTALL ----------
    install_match = re.search(r'(?:install|download|setup|get|set up)\s+([a-zA-Z0-9\-_\.]+)', text_lower)
    if install_match:
        package = install_match.group(1)
        pkg_map = {
            'git': 'git', 'python': 'python3 python3-pip', 'python3': 'python3 python3-pip',
            'node': 'nodejs npm', 'nodejs': 'nodejs npm', 'npm': 'nodejs npm',
            'java': 'default-jdk', 'gcc': 'gcc', 'g++': 'g++', 'make': 'make',
            'cmake': 'cmake', 'cargo': 'cargo', 'rustc': 'rustc',
            'pip': 'python3-pip', 'pip3': 'python3-pip', 'curl': 'curl',
            'wget': 'wget', 'unzip': 'unzip', 'docker': 'docker.io',
            'nmap': 'nmap', 'sqlmap': 'sqlmap', 'hydra': 'hydra',
            'john': 'john', 'aircrack': 'aircrack-ng',
        }
        pkg = pkg_map.get(package, package)
        return f"apt install {pkg} -y", f"Installing {package}"

    # ---------- DELETE ----------
    delete_match = re.search(r'(?:delete|remove|uninstall|rm|del)\s+(.+?)(?:\s*$)', text_lower)
    if delete_match:
        target = delete_match.group(1).strip()
        if ' ' not in target and '/' not in target:
            return f"apt remove {target} -y", f"Removing {target}"
        else:
            return f"rm -rf {target}", f"Deleting {target}"

    # ---------- UPDATE/UPGRADE ----------
    if 'update' in text_lower and 'upgrade' not in text_lower:
        return "apt update", "Updating package list"
    if 'upgrade' in text_lower:
        return "apt upgrade -y", "Upgrading packages"

    return None, None

def is_command(text):
    text_lower = text.lower().strip()

    if re.search(r'^(hello|hi|hey|namaste|kaise|kya|why|how|what|where|when|which|who|can|could|will|would|should|tell|explain|help|please|thank|thanks|good|bad|nice|great|awesome|cool|ok|okay|hmm|oh|really|seriously|maybe|perhaps|sometimes|always|never|often|rarely|usually|generally|specifically|basically|actually|honestly|literally|absolutely|definitely|certainly|sure|yeah|nah|yes|no)$', text_lower):
        return False

    if len(text_lower) > 200:
        return False

    patterns = [
        r'^create\s+',
        r'^make\s+',
        r'^generate\s+',
        r'^find\s+',
        r'^search\s+',
        r'^locate\s+',
        r'^(go to|cd)\s+',
        r'^(download|get)\s+',
        r'^run\s+',
        r'^(execute|start|launch)\s+',
        r'^(extract|unzip|untar|unarchive)\s+',
        r'^(edit|open|nano)\s+',
        r'^clear$',
        r'^(give|change|set|add).*(permission|perm|access|chmod|executable)',
        r'^chmod\s+',
        r'^(clone|download|get)\s+',
        r'^(install|download|setup|get|set up)\s+\w+',
        r'^(delete|remove|uninstall|rm|del)\s+',
        r'^(apt|pkg|pip|cargo|npm|yarn|gem|composer|brew|dnf|yum|pacman|zypper|emerge)\s+',
        r'^(git|wget|curl|ping|traceroute|dig|nslookup|host|netstat|ss|ip|ifconfig|route|ssh|scp|rsync|sftp|telnet|nc|ncat|socat)',
        r'^(ls|cd|pwd|mkdir|rm|cp|mv|cat|echo|date|whoami|uname|df|free|top|ps|kill|pkill|chmod|chown|chgrp|umask|ln|link|unlink|touch|head|tail|less|more|grep|awk|sed|sort|uniq|wc|find|locate|which|whereis|type|file|stat|du|mount|umount|fdisk|mkfs|fsck|parted|tar|gzip|gunzip|zip|unzip|bzip2|xz|7z)',
        r'^(python|python3|java|javac|gcc|g\+\+|cargo|rustc|node|npm|pip|pip3|ruby|gem|perl|php|go|scala|kotlin|swift|rustup)',
        r'^(update|upgrade|install|remove|purge|autoremove|clean|autoclean|dist-upgrade|full-upgrade)',
    ]

    for pattern in patterns:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return True
    return False

def chat():
    clear_screen()
    banner()

    while True:
        print("\033[1;32mYou:\033[0m ", end="")
        sys.stdout.flush()
        user_input = input()

        if user_input.lower() in ["exit", "quit", "bye", "bbye"]:
            print("\n👋 Bye bhai! Kal milte hain. 🙂")
            break

        if user_input.startswith("run:"):
            cmd = user_input[4:].strip()
            print(f"\n💡 Manual command: {cmd}")
            run_with_ai_fix(cmd, "Manual command")
            print()
            continue

        if is_command(user_input):
            cmd, desc = detect_command(user_input)
            if cmd:
                print(f"\n💡 Auto-detected: {cmd}")
                if cmd.startswith("cd "):
                    os.system(cmd)
                    clear_screen()
                    banner()
                    print("✅ Directory changed!\n")
                else:
                    run_with_ai_fix(cmd, desc if desc else "Command")
                print()
                continue
            else:
                print(f"\n💡 Executing: {user_input}")
                run_with_ai_fix(user_input, "Command")
                print()
                continue

        print("\033[1;36mAI:\033[0m ", end="")
        sys.stdout.flush()

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "meta/llama-3.1-70b-instruct",
            "messages": [
                {
                    "role": "system",
                    "content": """Always respond in Hinglish (Hindi+English mix) with casual words.
                    Rules: Use bhai, yaar, na, arre, wah, theek hai, chalo, accha.
                    Mix Hindi and English naturally.
                    Keep responses friendly, helpful, and short (2-3 lines)."""
                },
                {"role": "user", "content": user_input}
            ],
            "stream": True
        }

        try:
            resp = requests.post(URL, headers=headers, json=payload, stream=True, timeout=30)
            received = False

            for line in resp.iter_lines():
                if line:
                    try:
                        line_str = line.decode('utf-8').strip()
                        if line_str.startswith('data: '):
                            data_str = line_str[6:]
                            if data_str == '[DONE]':
                                break
                            data = json.loads(data_str)
                            if data.get('choices') and data['choices'][0].get('delta'):
                                content = data['choices'][0]['delta'].get('content', '')
                                if content:
                                    sys.stdout.write(content)
                                    sys.stdout.flush()
                                    received = True
                                    time.sleep(0.015)
                    except json.JSONDecodeError:
                        continue

            if not received:
                print("(Kuch response nahi aaya, phir se try kar)")
            print("\n")

        except requests.exceptions.Timeout:
            print("\n⚠️ Timeout (30s) — phir se try kar bhai!")
        except requests.exceptions.ConnectionError:
            print("\n⚠️ Internet check kar — connection nahi hai!")
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    chat()
