import sys
from file_manager import FileManager

def print_header(title):
    """
    Helper function to print styled header sections.
    """
    print("\n" + "=" * 50)
    print(f" {title.upper()} ".center(50, "-"))
    print("=" * 50)

def main():
    # Initialize the FileManager (creates the 'storage' directory inside the project folder)
    manager = FileManager()
    
    # Check if run with command-line arguments (access created file through terminal directly)
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "create-folder" and len(sys.argv) > 2:
            print(manager.create_folder(sys.argv[2]))
        elif command == "create-file" and len(sys.argv) > 2:
            content = sys.argv[3] if len(sys.argv) > 3 else ""
            print(manager.create_file(sys.argv[2], content))
        elif command == "read" and len(sys.argv) > 2:
            success, res = manager.read_file(sys.argv[2])
            print(res)
        elif command == "update" and len(sys.argv) > 3:
            append_mode = "--append" in sys.argv or "-a" in sys.argv
            content_args = [arg for arg in sys.argv[3:] if arg not in ("--append", "-a")]
            content = " ".join(content_args)
            print(manager.update_file(sys.argv[2], content, append=append_mode))
        elif command == "delete" and len(sys.argv) > 2:
            print(manager.delete_file(sys.argv[2]))
        elif command == "list":
            items = manager.list_contents()
            if not items:
                print("The storage directory is empty.")
            else:
                print(f"{'TYPE':<8} | {'PATH':<25} | {'SIZE (Bytes)':<12} | {'CREATED AT':<19}")
                print("-" * 70)
                for item in items:
                    size_str = str(item['size']) if item['type'] == 'File' else '-'
                    print(f"{item['type']:<8} | {item['path']:<25} | {size_str:<12} | {item['created']:<19}")
        elif command == "search" and len(sys.argv) > 2:
            matches = manager.search_files(sys.argv[2])
            if not matches:
                print("No matches found.")
            else:
                for m in matches:
                    print(f"{m['type']}: {m['path']}")
        elif command == "export" and len(sys.argv) > 2:
            print(manager.export_to_word(sys.argv[2]))
        elif command == "open" and len(sys.argv) > 2:
            print(manager.open_file(sys.argv[2]))
        else:
            print("\nError: Unknown command or missing arguments.")
            print("\nCommand Line Usage:")
            print("  python main.py list")
            print("  python main.py create-folder <folder_name>")
            print("  python main.py create-file <file_name> \"[content]\"")
            print("  python main.py read <file_name>")
            print("  python main.py update <file_name> \"[content]\" [--append]")
            print("  python main.py delete <file_name>")
            print("  python main.py search <query>")
            print("  python main.py export <file_name>")
            print("  python main.py open <file_name>")
        sys.exit(0)

    while True:
        print_header("Python File Management System")
        print(" 1. Create a Folder")
        print(" 2. Create a Text Document (.txt)")
        print(" 3. List All Folders and Files (with details)")
        print(" 4. Read a Text Document")
        print(" 5. Update a Text Document (Overwrite / Append)")
        print(" 6. Delete a Folder or Document")
        print(" 7. Search Folders and Files by Name")
        print(" 8. Export a Text Document to Microsoft Word (.docx)")
        print(" 9. Open/Access a Document in default System Editor (e.g. Notepad)")
        print(" 10. Exit")
        print("-" * 50)
        
        choice = input("Enter your choice (1-10): ").strip()
        
        if choice == "1":
            print_header("Create Folder")
            folder_name = input("Enter new folder name (e.g. 'notes' or 'work/letters'): ").strip()
            if not folder_name:
                print("Error: Folder name cannot be empty.")
                continue
            result = manager.create_folder(folder_name)
            print(f"\nResult: {result}")
            
        elif choice == "2":
            print_header("Create Text Document")
            file_name = input("Enter new document name (e.g., 'todo.txt' or 'work/letter.txt'): ").strip()
            if not file_name:
                print("Error: Document name cannot be empty.")
                continue
            print("Enter document content (press Enter on empty line to finish):")
            lines = []
            while True:
                line = input()
                if line == "":
                    break
                lines.append(line)
            content = "\n".join(lines)
            result = manager.create_file(file_name, content)
            print(f"\nResult: {result}")
            
        elif choice == "3":
            print_header("Folders and Files List")
            items = manager.list_contents()
            
            if not items:
                print("The storage directory is empty.")
            else:
                # Display contents in a structured table-like output
                print(f"{'TYPE':<8} | {'PATH':<25} | {'SIZE (Bytes)':<12} | {'CREATED AT':<19}")
                print("-" * 70)
                for item in items:
                    size_str = str(item['size']) if item['type'] == 'File' else '-'
                    print(f"{item['type']:<8} | {item['path']:<25} | {size_str:<12} | {item['created']:<19}")
            print("-" * 70)
            
        elif choice == "4":
            print_header("Read Text Document")
            file_name = input("Enter document path to read: ").strip()
            if not file_name:
                print("Error: Document name cannot be empty.")
                continue
            success, content = manager.read_file(file_name)
            if success:
                print("\n--- FILE CONTENTS ---")
                print(content)
                print("---------------------")
            else:
                print(f"\nResult: {content}")
                
        elif choice == "5":
            print_header("Update Text Document")
            file_name = input("Enter document path to update: ").strip()
            if not file_name:
                print("Error: Document name cannot be empty.")
                continue
            
            # Check if file exists first to avoid unnecessary input
            success, check_res = manager.read_file(file_name)
            if not success:
                print(f"\nError: {check_res}")
                continue
                
            print("Current Content Preview:")
            print("--- Preview Start ---")
            lines = check_res.splitlines()
            preview = "\n".join(lines[:5])
            print(preview)
            if len(lines) > 5:
                print("... [truncated]")
            print("--- Preview End ---")
            
            print("\nUpdate Method:")
            print(" 1. Append (Add to the end of the file)")
            print(" 2. Overwrite (Replace entire contents)")
            sub_choice = input("Select update method (1-2): ").strip()
            
            if sub_choice not in ["1", "2"]:
                print("Invalid update choice. Returning to main menu.")
                continue
                
            append_mode = (sub_choice == "1")
            
            print("\nEnter new content (press Enter on empty line to finish):")
            lines = []
            while True:
                line = input()
                if line == "":
                    break
                lines.append(line)
            new_content = "\n".join(lines)
            
            result = manager.update_file(file_name, new_content, append=append_mode)
            print(f"\nResult: {result}")
            
        elif choice == "6":
            print_header("Delete Folder or Document")
            path_name = input("Enter path of the item to delete (warning: folders will delete recursively!): ").strip()
            if not path_name:
                print("Error: Path name cannot be empty.")
                continue
            
            confirm = input(f"Are you absolutely sure you want to delete '{path_name}'? (yes/no): ").strip().lower()
            if confirm in ["yes", "y"]:
                result = manager.delete_file(path_name)
                print(f"\nResult: {result}")
            else:
                print("\nDeletion cancelled.")
                
        elif choice == "7":
            print_header("Search Folders and Files")
            query = input("Enter search term (part of name): ").strip()
            if not query:
                print("Error: Search query cannot be empty.")
                continue
            matches = manager.search_files(query)
            
            if not matches:
                print(f"No files or folders matching '{query}' were found.")
            else:
                print(f"Found {len(matches)} matches:")
                print(f"{'TYPE':<8} | {'PATH':<25} | {'SIZE (Bytes)':<12} | {'CREATED AT':<19}")
                print("-" * 70)
                for item in matches:
                    size_str = str(item['size']) if item['type'] == 'File' else '-'
                    print(f"{item['type']:<8} | {item['path']:<25} | {size_str:<12} | {item['created']:<19}")
            print("-" * 70)
            
        elif choice == "8":
            print_header("Export to Microsoft Word (.docx)")
            file_name = input("Enter the name/path of the text document to export: ").strip()
            if not file_name:
                print("Error: Document name cannot be empty.")
                continue
            result = manager.export_to_word(file_name)
            print(f"\nResult: {result}")
            
        elif choice == "9":
            print_header("Open/Access File in System Editor")
            file_name = input("Enter the name/path of the file to open: ").strip()
            if not file_name:
                print("Error: File name cannot be empty.")
                continue
            result = manager.open_file(file_name)
            print(f"\nResult: {result}")
            
        elif choice == "10":
            print("\nThank you for using the Python File Management System. Goodbye!")
            sys.exit(0)
            
        else:
            print("Invalid selection. Please choose an option between 1 and 10.")
            
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram terminated by user. Goodbye!")
        sys.exit(0)
