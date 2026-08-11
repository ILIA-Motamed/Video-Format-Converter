# FileChecker.py

import time
import colorama
from colorama import init, Cursor, Fore, Back, Style
import os
import json



def Check ():
    # مقداردهی اولیه (برای ویندوز)
    init()

    def load_file_list_from_json(json_file="file_list.json"):
        """
        Load file list from JSON file
        Returns a list of tuples (filepath, size_bytes)
        """
        file_list = []
        
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Process each category in the JSON
            for category, files in data.items():
                for file_info in files:
                    # Construct the full path
                    if category == "MainFolder":
                        # Files in the main folder (no subdirectory)
                        filepath = file_info['filename']
                    else:
                        # Files in subdirectories
                        filepath = os.path.join(category, file_info['filename'])
                    
                    # Add to list as tuple (filepath, size_bytes)
                    file_list.append((filepath, file_info['size_bytes']))
            
            return file_list
            
        except FileNotFoundError:
            print(Fore.RED + f"Error: JSON file '{json_file}' not found!" + Fore.RESET)
            return []
        except json.JSONDecodeError as e:
            print(Fore.RED + f"Error: Invalid JSON format - {e}" + Fore.RESET)
            return []
        except Exception as e:
            print(Fore.RED + f"Error loading JSON: {e}" + Fore.RESET)
            return []

    # Load file list from JSON
    FileList = load_file_list_from_json("file_list.json")

    # If JSON loading failed, use empty list
    if not FileList:
        print(Fore.YELLOW + "Warning: No files loaded from JSON. Exiting..." + Fore.RESET)
        exit()

    os.system('cls' if os.name == 'nt' else 'clear')

    print(Fore.MAGENTA, "Check Files", len(FileList), end="")
    time.sleep(1.5)

    # Statistics counters
    total_files = len(FileList)
    files_exist = 0
    files_missing = 0
    files_corrupted = 0  # Files that exist but have wrong size or content
    files_incomplete = 0  # Files with incorrect starting/ending markers

    line = 0
    for i in FileList:
        line = line + 4
        
        print(Fore.CYAN, Cursor.POS(1, line), "File: ", i[0], end="")
        print(Cursor.POS(40, line), "  size: ", round(i[1] / 1024, 2))
        
        time.sleep(0.02)
        
        file_status = "exists"  # Track status: exists, missing, corrupted, incomplete
        
        if i[0].endswith(".py"):
            try:
                os.path.getsize(i[0])
                print(Cursor.POS(0, line + 1), Fore.WHITE, "├──", Fore.GREEN, "File exists", end="")
                print(Cursor.POS(42, line + 1), "✓")
                files_exist += 1
                file_status = "exists"
                
                with open(i[0], 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                    first_line = lines[0].strip()
                    last_line = lines[-1].strip()
                    
                    start_correct = first_line == f"# {i[0]}"
                    end_correct = last_line == f"# {i[0]} END"
                    
                    if start_correct:
                        print(Cursor.POS(0, line + 1), Fore.WHITE, "├──", Fore.GREEN, "The file starting is correct   ", end="")
                        print(Cursor.POS(42, line + 1), "✓")
                    else:
                        print(Cursor.POS(0, line + 2), Fore.WHITE, "├──", Fore.YELLOW, "The file starting is incorrect!", end="")
                        print(Cursor.POS(42, line + 2), "X")
                        files_incomplete += 1
                        file_status = "incomplete"
                    
                    if end_correct:
                        print(Cursor.POS(0, line + 1), Fore.WHITE, "└──", Fore.GREEN, "The file ending is correct   ", end="")
                        print(Cursor.POS(42, line + 1), "✓")
                    else:
                        print(Cursor.POS(0, line + 2), Fore.WHITE, "└──", Fore.YELLOW, "The file ending is incorrect! ", end="")
                        print(Cursor.POS(42, line + 2), "X")
                        if file_status != "incomplete":  # Only count if not already counted
                            files_incomplete += 1
                            file_status = "incomplete"
            
            except:
                print(Cursor.POS(0, line + 2), Fore.WHITE, "└──", Fore.RED, "File does not exist", end="")
                print(Cursor.POS(42, line + 2), "X")
                files_missing += 1
                file_status = "missing"
            
            print("\n")
        else:
            try:
                fileSize = os.path.getsize(i[0])
                print(Cursor.POS(0, line + 1), Fore.WHITE, "├──", Fore.GREEN, "File exists", end="")
                print(Cursor.POS(42, line + 1), "✓")
                files_exist += 1
                file_status = "exists"
                
                if fileSize == i[1]:
                    print(Cursor.POS(0, line + 1), Fore.WHITE, "└──", Fore.GREEN, "The file size is correct   ", end="")
                    print(Cursor.POS(42, line + 1), "✓")
                else:
                    print(Cursor.POS(0, line + 2), Fore.WHITE, "└──", Fore.YELLOW, f"The file size is incorrect! Expected: {i[1]} bytes, Got: {fileSize} bytes", end="")
                    print(Cursor.POS(42, line + 2), "X")
                    files_corrupted += 1
                    file_status = "corrupted"
            
            except:
                print(Cursor.POS(0, line + 2), Fore.WHITE, "└──", Fore.RED, "File does not exist        ", end="")
                print(Cursor.POS(42, line + 2), "X")
                files_missing += 1
                file_status = "missing"
            
            print("\n")

    # Display final summary
    print("\n" + "=" * 60)
    print(Fore.CYAN + Style.BRIGHT + "📊 FINAL SUMMARY" + Style.RESET_ALL)
    print("=" * 60)

    print(f"{Fore.GREEN}✅ Total files checked: {Style.BRIGHT}{total_files}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✅ Files exist: {Style.BRIGHT}{files_exist}{Style.RESET_ALL}")
    print(f"{Fore.RED}❌ Files missing: {Style.BRIGHT}{files_missing}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠️  Files corrupted (wrong size): {Style.BRIGHT}{files_corrupted}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠️  Files incomplete (wrong content): {Style.BRIGHT}{files_incomplete}{Style.RESET_ALL}")

    # Calculate total issues
    total_issues = files_missing + files_corrupted + files_incomplete
    if total_issues == 0:
        print(f"\n{Fore.GREEN}🎉 ALL FILES ARE PERFECT! No issues found.{Style.RESET_ALL}")
    elif files_missing > 0:
        print(f"\n{Fore.RED}⚠️  CRITICAL: {files_missing} file(s) are missing!{Style.RESET_ALL}")
    elif total_issues > 0:
        print(f"\n{Fore.YELLOW}⚠️  {total_issues} file(s) have issues that need attention.{Style.RESET_ALL}")

    # Show percentage of healthy files
    healthy_files = total_files - total_issues
    health_percentage = (healthy_files / total_files) * 100 if total_files > 0 else 0
    print(f"\n{Fore.CYAN}📈 Health status: {Style.BRIGHT}{health_percentage:.1f}%{Style.RESET_ALL}")

    # Show progress bar for health
    bar_length = 40
    filled_length = int(bar_length * health_percentage / 100)
    bar = '█' * filled_length + '░' * (bar_length - filled_length)

    if health_percentage >= 90:
        print(f"{Fore.GREEN}{bar} {health_percentage:.1f}%{Style.RESET_ALL}")
    elif health_percentage >= 70:
        print(f"{Fore.YELLOW}{bar} {health_percentage:.1f}%{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}{bar} {health_percentage:.1f}%{Style.RESET_ALL}")

    print("\n" + "=" * 60)

    print(Fore.RESET, end="")


    
# input("Press Enter to exit")

# FileChecker.py END