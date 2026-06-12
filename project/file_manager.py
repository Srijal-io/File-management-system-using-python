import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from docx import Document

class FileManager:
    """
    A class to manage file operations within a dedicated storage directory.
    Provides standard CRUD operations, listing, metadata extraction, search, 
    logging, and Word document (.docx) export functionality.
    """
    
    def __init__(self, storage_name="storage"):
        """
        Initializes the FileManager with a dedicated storage directory.
        Sets up the storage folder and file operation logger.
        """
        # Define the base directory of the project and resolve storage directory
        # Using pathlib makes path manipulations platform-independent (Windows/macOS/Linux)
        self.project_dir = Path(__file__).parent.resolve()
        self.storage_dir = self.project_dir / storage_name
        
        # Ensure that the storage directory exists
        self.storage_dir.mkdir(exist_ok=True)
        
        # Configure logging to write into a log file within the storage folder
        self.log_file = self.storage_dir / "file_operations.log"
        self._setup_logger()
        
        self.logger.info("FileManager initialized. Storage directory: %s", self.storage_dir)

    def _setup_logger(self):
        """
        Sets up a standard Python logger that outputs logs both to a file and console
        so beginners can trace how logs are generated.
        """
        self.logger = logging.getLogger("FileManagerLogger")
        self.logger.setLevel(logging.INFO)
        
        # Avoid duplicate handlers if the logger is re-initialized
        if not self.logger.handlers:
            # File handler to write logs to storage/file_operations.log
            file_handler = logging.FileHandler(self.log_file, encoding="utf-8")
            file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)

    def _resolve_path(self, relative_path: str) -> Path:
        """
        Resolves a user-provided relative path and checks if it lies safely
        within the storage folder. This prevents Directory Traversal security vulnerabilities.
        """
        # Resolve the absolute path of the target
        resolved = (self.storage_dir / relative_path).resolve()
        
        # Ensure the resolved path is inside the storage directory
        if not resolved.is_relative_to(self.storage_dir.resolve()):
            raise ValueError(f"Security Alert: '{relative_path}' attempts to access files outside the storage directory.")
        
        return resolved

    def create_folder(self, folder_name: str) -> str:
        """
        Creates a new folder inside the storage directory.
        """
        try:
            target_path = self._resolve_path(folder_name)
            
            # Check if it already exists
            if target_path.exists():
                return f"Error: Folder or file '{folder_name}' already exists."
            
            # Create directory (including parent directories if needed)
            target_path.mkdir(parents=True, exist_ok=True)
            
            message = f"Folder '{folder_name}' created successfully."
            self.logger.info(message)
            return message
            
        except Exception as e:
            error_msg = f"Failed to create folder '{folder_name}': {e}"
            self.logger.error(error_msg)
            return error_msg

    def create_file(self, file_name: str, content: str = "") -> str:
        """
        Creates a new text document (.txt) inside the storage directory.
        """
        try:
            # Ensure the file ends with .txt if it does not have an extension
            if not Path(file_name).suffix:
                file_name += ".txt"
                
            target_path = self._resolve_path(file_name)
            
            # Check if file already exists
            if target_path.exists():
                return f"Error: File '{file_name}' already exists."
            
            # Ensure the parent folder exists
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write the content to the file using pathlib's write_text
            target_path.write_text(content, encoding="utf-8")
            
            message = f"File '{file_name}' created successfully."
            self.logger.info(message)
            return message
            
        except Exception as e:
            error_msg = f"Failed to create file '{file_name}': {e}"
            self.logger.error(error_msg)
            return error_msg

    def read_file(self, file_name: str) -> tuple[bool, str]:
        """
        Reads and returns the contents of a text file inside the storage directory.
        Returns a tuple: (success_boolean, file_content_or_error_message).
        """
        try:
            # Auto-append .txt if missing and file without it does not exist
            path_obj = Path(file_name)
            if not path_obj.suffix and not self._resolve_path(file_name).exists():
                file_name += ".txt"
                
            target_path = self._resolve_path(file_name)
            
            if not target_path.exists():
                return False, f"Error: File '{file_name}' not found."
            
            if not target_path.is_file():
                return False, f"Error: '{file_name}' is a directory, not a file."
            
            # Read all file contents
            content = target_path.read_text(encoding="utf-8")
            self.logger.info("File '%s' read successfully.", file_name)
            return True, content
            
        except Exception as e:
            error_msg = f"Failed to read file '{file_name}': {e}"
            self.logger.error(error_msg)
            return False, error_msg

    def update_file(self, file_name: str, content: str, append: bool = False) -> str:
        """
        Updates an existing text file inside the storage directory.
        Allows overwriting the entire content or appending to the end of it.
        """
        try:
            path_obj = Path(file_name)
            if not path_obj.suffix and not self._resolve_path(file_name).exists():
                file_name += ".txt"
                
            target_path = self._resolve_path(file_name)
            
            if not target_path.exists():
                return f"Error: File '{file_name}' not found. Please create it first."
            
            if not target_path.is_file():
                return f"Error: '{file_name}' is a directory."
            
            if append:
                # Open in append mode ('a') to add content at the end
                with open(target_path, "a", encoding="utf-8") as f:
                    # Write with a leading newline if the file is not empty
                    if target_path.stat().st_size > 0:
                        f.write("\n")
                    f.write(content)
                message = f"File '{file_name}' updated successfully (appended content)."
            else:
                # Overwrite entire content
                target_path.write_text(content, encoding="utf-8")
                message = f"File '{file_name}' updated successfully (overwrote content)."
                
            self.logger.info(message)
            return message
            
        except Exception as e:
            error_msg = f"Failed to update file '{file_name}': {e}"
            self.logger.error(error_msg)
            return error_msg

    def delete_file(self, path_name: str) -> str:
        """
        Deletes a file or directory inside the storage directory.
        """
        try:
            target_path = self._resolve_path(path_name)
            
            if not target_path.exists():
                # Try with .txt suffix in case the user omitted it
                if not Path(path_name).suffix:
                    target_path = self._resolve_path(path_name + ".txt")
            
            if not target_path.exists():
                return f"Error: Path '{path_name}' not found."
            
            # Check if target is a file
            if target_path.is_file():
                target_path.unlink()
                message = f"File '{target_path.name}' deleted successfully."
            # Check if target is a directory
            elif target_path.is_dir():
                # Check if it has contents
                contents = list(target_path.iterdir())
                if contents:
                    # For safety, let's warn the beginner user and require them to clear it, 
                    # or recursively delete. Let's delete recursively to keep it simple but functional.
                    self._delete_directory_recursive(target_path)
                    message = f"Folder '{target_path.name}' and all its contents deleted successfully."
                else:
                    target_path.rmdir()
                    message = f"Empty folder '{target_path.name}' deleted successfully."
            
            self.logger.info(message)
            return message
            
        except Exception as e:
            error_msg = f"Failed to delete '{path_name}': {e}"
            self.logger.error(error_msg)
            return error_msg

    def _delete_directory_recursive(self, path_obj: Path):
        """
        Helper method to recursively delete directory files and folders.
        """
        for child in path_obj.iterdir():
            if child.is_file():
                child.unlink()
            elif child.is_dir():
                self._delete_directory_recursive(child)
        path_obj.rmdir()

    def list_contents(self) -> list[dict]:
        """
        Traverses the storage directory and retrieves details about all files and folders.
        Includes metadata: path, type, size (bytes), and creation date.
        """
        items_list = []
        try:
            # We recursively scan all items under storage using rglob("*")
            # Exclude the logger file itself to prevent cluttering list results
            for path in self.storage_dir.rglob("*"):
                if path == self.log_file:
                    continue
                
                # Get path relative to the storage directory
                relative_path = path.relative_to(self.storage_dir)
                
                # Fetch statistics
                stat_info = path.stat()
                size = stat_info.st_size if path.is_file() else 0
                
                # st_ctime represents creation time on Windows
                created_time = datetime.fromtimestamp(stat_info.st_ctime).strftime("%Y-%m-%d %H:%M:%S")
                
                items_list.append({
                    "name": path.name,
                    "path": str(relative_path),
                    "type": "Folder" if path.is_dir() else "File",
                    "size": size,
                    "created": created_time
                })
            
            # Sort folders first, then files alphabetically by path
            items_list.sort(key=lambda x: (x["type"] != "Folder", x["path"].lower()))
            return items_list
            
        except Exception as e:
            self.logger.error("Failed to list storage contents: %s", e)
            return []

    def search_files(self, query: str) -> list[dict]:
        """
        Searches for files or folders in the storage directory whose names contain the query.
        Returns a list of matching item dictionaries with metadata.
        """
        query_lower = query.lower()
        all_items = self.list_contents()
        matches = [item for item in all_items if query_lower in item["name"].lower()]
        self.logger.info("Search performed for query '%s'. Found %d matches.", query, len(matches))
        return matches

    def export_to_word(self, file_name: str) -> str:
        """
        Reads an existing text document inside the storage directory, exports
        its content as a formatted Microsoft Word (.docx) file, and saves it
        in the same directory where the text file resides.
        """
        try:
            # Auto-append .txt if missing
            path_obj = Path(file_name)
            if not path_obj.suffix and not self._resolve_path(file_name).exists():
                file_name += ".txt"
                
            text_file_path = self._resolve_path(file_name)
            
            if not text_file_path.exists():
                return f"Error: Text file '{file_name}' not found."
            
            if not text_file_path.is_file():
                return f"Error: '{file_name}' is not a file."
            
            # Construct the exported docx filename
            docx_file_path = text_file_path.with_suffix(".docx")
            
            # Read original text content
            content = text_file_path.read_text(encoding="utf-8")
            
            # Generate the word document using python-docx library
            doc = Document()
            
            # Add a title to the document based on the file name
            doc.add_heading(text_file_path.stem.replace("_", " ").title(), level=0)
            
            # Add metadata block
            doc.add_paragraph(f"Exported by Python File Manager on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            doc.add_paragraph("=" * 40)
            
            # Write paragraphs based on original newlines
            paragraphs = content.split("\n")
            for para in paragraphs:
                doc.add_paragraph(para)
                
            # Save the docx document
            doc.save(docx_file_path)
            
            # Calculate the relative path of the new docx file to return
            rel_docx_path = docx_file_path.relative_to(self.storage_dir)
            message = f"Document successfully exported to Microsoft Word at: '{rel_docx_path}'"
            self.logger.info(message)
            return message
            
        except Exception as e:
            error_msg = f"Failed to export '{file_name}' to Word: {e}"
            self.logger.error(error_msg)
            return error_msg

    def open_file(self, file_name: str) -> str:
        """
        Opens the specified file or folder using the operating system's default program.
        This allows the user to access and view/edit the file directly from the terminal.
        """
        try:
            path_obj = Path(file_name)
            if not path_obj.suffix and not self._resolve_path(file_name).exists():
                file_name += ".txt"
                
            target_path = self._resolve_path(file_name)
            
            if not target_path.exists():
                return f"Error: '{file_name}' not found."
            
            # Open file with default OS application
            if os.name == 'nt':  # Windows
                os.startfile(target_path)
            elif sys.platform == 'darwin':  # macOS
                import subprocess
                subprocess.run(['open', str(target_path)], check=True)
            else:  # Linux / Unix
                import subprocess
                subprocess.run(['xdg-open', str(target_path)], check=True)
                
            message = f"Opened '{file_name}' in the default system application."
            self.logger.info(message)
            return message
        except Exception as e:
            error_msg = f"Failed to open '{file_name}': {e}"
            self.logger.error(error_msg)
            return error_msg
