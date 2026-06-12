import sys
from pathlib import Path
from file_manager import FileManager

def run_tests():
    print("Starting automated system verification for FileManager...")
    
    # Use a custom storage folder for tests to avoid mess
    manager = FileManager(storage_name="test_storage")
    
    # 1. Create folder
    print("\n--- 1. Creating folder 'test_folder' ---")
    res1 = manager.create_folder("test_folder")
    print(res1)
    assert "successfully" in res1, "Folder creation failed"
    
    # 2. Create file
    print("\n--- 2. Creating text document 'test_folder/sample.txt' ---")
    content = "Hello, this is a beginner-friendly file manager written in Python."
    res2 = manager.create_file("test_folder/sample.txt", content)
    print(res2)
    assert "successfully" in res2, "File creation failed"
    
    # 3. Read file
    print("\n--- 3. Reading 'test_folder/sample.txt' ---")
    success, read_content = manager.read_file("test_folder/sample.txt")
    print(f"Success: {success}")
    print(f"Content: {read_content}")
    assert success is True, "Reading file failed"
    assert read_content == content, "File content mismatch"
    
    # 4. Update file (Append)
    print("\n--- 4. Appending to 'test_folder/sample.txt' ---")
    append_text = "Adding bonus features like search and docx export."
    res4 = manager.update_file("test_folder/sample.txt", append_text, append=True)
    print(res4)
    assert "successfully" in res4, "Appending to file failed"
    
    # Verify appended content
    success, read_content = manager.read_file("test_folder/sample.txt")
    print(f"New Content: {read_content}")
    assert append_text in read_content, "Appended text not found in file"
    
    # 5. Search files
    print("\n--- 5. Searching files for query 'sample' ---")
    matches = manager.search_files("sample")
    print(f"Matches found: {len(matches)}")
    for m in matches:
        print(f"Found: {m['path']} ({m['type']})")
    assert len(matches) >= 1, "File search failed"
    
    # 6. Export to Microsoft Word
    print("\n--- 6. Exporting to Microsoft Word (.docx) ---")
    res6 = manager.export_to_word("test_folder/sample.txt")
    print(res6)
    assert "successfully" in res6, "Exporting to word failed"
    
    # Verify docx exists in storage
    docx_path = manager._resolve_path("test_folder/sample.docx")
    assert docx_path.exists(), "Docx file was not created"
    print(f"Verified Word Document exists: {docx_path.name}")
    
    # 7. List folders and files with details
    print("\n--- 7. Listing all storage contents ---")
    items = manager.list_contents()
    for item in items:
        print(f"Type: {item['type']:<6} | Path: {item['path']:<25} | Size: {item['size']:<5} Bytes | Created: {item['created']}")
    assert len(items) >= 3, "Listing contents failed" # Folder, txt file, docx file
    
    # 8. Check security resolution (traverse check)
    print("\n--- 8. Security Check: Prevent directory traversal ---")
    try:
        manager._resolve_path("../dangerous_file.txt")
        print("FAIL: Security vulnerability detected! Directory traversal allowed.")
        sys.exit(1)
    except ValueError as ve:
        print(f"PASS: Prevented traversal outside storage. Error caught: {ve}")
        
    # 9. Clean up test_storage
    print("\n--- 9. Cleaning up test_storage folder ---")
    res_del_txt = manager.delete_file("test_folder/sample.txt")
    print(res_del_txt)
    res_del_docx = manager.delete_file("test_folder/sample.docx")
    print(res_del_docx)
    res_del_folder = manager.delete_file("test_folder")
    print(res_del_folder)
    
    # Delete test_storage base folder
    if manager.log_file.exists():
        manager.logger.handlers.clear() # Release file lock to allow deletion
        manager.log_file.unlink()
    manager.storage_dir.rmdir()
    print("Cleaned up and deleted test storage directory.")
    
    print("\n==================================================")
    print(" ALL TESTS PASSED SUCCESSFULLY! SYSTEM STABLE. ")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
