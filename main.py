#!/usr/bin/env python3
"""
File Organizer Automation Script
Automatically organizes files in a directory by their extensions
"""

import os
import shutil
from pathlib import Path
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('file_organizer.log'),
        logging.StreamHandler()
    ]
)

class FileOrganizer:
    def __init__(self, source_directory):
        self.source_directory = Path(source_directory)
        
        # Define file type categories
        self.file_categories = {
            'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
            'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'],
            'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv'],
            'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg'],
            'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
            'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c'],
            'Spreadsheets': ['.xlsx', '.xls', '.csv', '.ods']
        }
    
    def create_directories(self):
        """Create category directories if they don't exist"""
        for category in self.file_categories.keys():
            category_path = self.source_directory / category
            category_path.mkdir(exist_ok=True)
            logging.info(f"Ensured directory exists: {category_path}")
    
    def get_file_category(self, file_extension):
        """Determine which category a file belongs to based on its extension"""
        file_extension = file_extension.lower()
        
        for category, extensions in self.file_categories.items():
            if file_extension in extensions:
                return category
        
        return 'Others'  # Default category for unrecognized extensions
    
    def organize_files(self, dry_run=False):
        """Organize files in the source directory"""
        if not self.source_directory.exists():
            logging.error(f"Source directory does not exist: {self.source_directory}")
            return
        
        if not dry_run:
            self.create_directories()
            # Create 'Others' directory for miscellaneous files
            others_path = self.source_directory / 'Others'
            others_path.mkdir(exist_ok=True)
        
        moved_files = 0
        skipped_files = 0
        
        # Get all files in the source directory (excluding subdirectories)
        files = [f for f in self.source_directory.iterdir() if f.is_file()]
        
        for file_path in files:
            # Skip hidden files and log files
            if file_path.name.startswith('.') or file_path.name == 'file_organizer.log':
                skipped_files += 1
                continue
            
            # Get file extension and category
            file_extension = file_path.suffix
            category = self.get_file_category(file_extension)
            
            # Define destination path
            destination_dir = self.source_directory / category
            destination_path = destination_dir / file_path.name
            
            # Handle filename conflicts
            counter = 1
            original_destination = destination_path
            while destination_path.exists():
                stem = original_destination.stem
                suffix = original_destination.suffix
                destination_path = destination_dir / f"{stem}_{counter}{suffix}"
                counter += 1
            
            if dry_run:
                logging.info(f"[DRY RUN] Would move: {file_path.name} → {category}/{destination_path.name}")
            else:
                try:
                    shutil.move(str(file_path), str(destination_path))
                    logging.info(f"Moved: {file_path.name} → {category}/{destination_path.name}")
                    moved_files += 1
                except Exception as e:
                    logging.error(f"Error moving {file_path.name}: {e}")
                    skipped_files += 1
        
        # Print summary
        if dry_run:
            logging.info(f"DRY RUN COMPLETE: {len(files)} files would be processed")
        else:
            logging.info(f"ORGANIZATION COMPLETE: {moved_files} files moved, {skipped_files} files skipped")

def main():
    print("🗂️  File Organizer Automation Script")
    print("=" * 40)
    
    # Get source directory from user
    while True:
        source_dir = input("Enter the directory path to organize (or 'quit' to exit): ").strip()
        
        if source_dir.lower() == 'quit':
            print("Goodbye!")
            return
        
        if source_dir == '':
            source_dir = '.'  # Current directory
        
        source_path = Path(source_dir).resolve()
        
        if not source_path.exists():
            print(f"❌ Directory doesn't exist: {source_path}")
            continue
        
        if not source_path.is_dir():
            print(f"❌ Path is not a directory: {source_path}")
            continue
        
        break
    
    print(f"📁 Working with directory: {source_path}")
    
    # Ask for dry run
    dry_run_choice = input("Perform a dry run first? (y/n): ").strip().lower()
    dry_run = dry_run_choice in ['y', 'yes']
    
    # Create organizer and run
    organizer = FileOrganizer(source_path)
    
    if dry_run:
        print("\n🔍 Running in DRY RUN mode (no files will be moved)...")
        organizer.organize_files(dry_run=True)
        
        proceed = input("\nProceed with actual organization? (y/n): ").strip().lower()
        if proceed in ['y', 'yes']:
            print("\n📦 Organizing files...")
            organizer.organize_files(dry_run=False)
        else:
            print("Operation cancelled.")
    else:
        print("\n📦 Organizing files...")
        organizer.organize_files(dry_run=False)

if __name__ == "__main__":
    main()
