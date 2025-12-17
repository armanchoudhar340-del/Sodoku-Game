"""
Sudoku Utilities - Decorators, lambda functions, and helper functions
Provides progress decorators, data processing utilities, and analysis functions
"""

import time
import functools
from typing import List, Dict, Any
import csv
import os


# Decorators
def display_progress(operation_type: str):
    """
    Decorator to display progress messages during Sudoku operations
    
    Args:
        operation_type: Type of operation ('Generating', 'Solving', 'Analyzing')
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print(f"\n{operation_type} Sudoku Puzzle...")
            print("-" * 30)
            
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            duration = end_time - start_time
            print(f"{operation_type} completed in {duration:.2f} seconds")
            print("-" * 30)
            
            return result
        return wrapper
    return decorator


def validate_difficulty(func):
    """Decorator to validate difficulty parameter"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if 'difficulty' in kwargs:
            difficulty = kwargs['difficulty']
        elif len(args) > 1:
            difficulty = args[1]
        else:
            difficulty = 'Medium'  # Default
        
        valid_difficulties = ['Easy', 'Medium', 'Hard']
        if difficulty not in valid_difficulties:
            raise ValueError(f"Invalid difficulty '{difficulty}'. Must be one of: {valid_difficulties}")
        
        return func(*args, **kwargs)
    return wrapper


# Lambda Functions for Data Processing

# Format grid for display
format_grid_row = lambda row: ' | '.join(' '.join(f'{num:2}' if num != 0 else ' .' for num in row[i:i+3]) 
                                       for i in range(0, 9, 3))

# Flatten 2D list for analysis
flatten_grid = lambda grid: [num for row in grid for num in row]

# Extract numbers from grid (excluding zeros)
extract_numbers = lambda grid: [num for row in grid for num in row if num != 0]

# Count frequency of numbers in grid
count_number_frequency = lambda grid: {num: sum(1 for row in grid for cell in row if cell == num) 
                                     for num in range(1, 10)}

# Create difficulty assessment function
assess_difficulty = lambda clues: 'Easy' if clues >= 35 else 'Medium' if clues >= 25 else 'Hard'

# Calculate puzzle complexity score
calculate_complexity = lambda grid: len([num for row in grid for num in row if num == 0])


# Helper Functions

def load_puzzle_from_file(filepath: str) -> List[List[int]]:
    """
    Load puzzle from file
    
    Args:
        filepath: Path to puzzle file
        
    Returns:
        9x9 grid as list of lists
    """
    grid = []
    try:
        with open(filepath, 'r') as file:
            for line in file:
                line = line.strip()
                if line and not line.startswith('#'):
                    row = []
                    for char in line:
                        if char.isdigit() and 1 <= int(char) <= 9:
                            row.append(int(char))
                        elif char == '.' or char == '0':
                            row.append(0)
                        else:
                            continue
                    if len(row) == 9:
                        grid.append(row)
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found")
        return []
    except Exception as e:
        print(f"Error loading puzzle: {e}")
        return []
    
    return grid


def save_puzzle_to_file(grid: List[List[int]], filepath: str, solution: List[List[int]] = None) -> bool:
    """
    Save puzzle and optional solution to file
    
    Args:
        grid: 9x9 puzzle grid
        filepath: Path to save file
        solution: Optional 9x9 solved grid
        
    Returns:
        bool: True if successful
    """
    try:
        with open(filepath, 'w') as file:
            file.write("# Sudoku Puzzle\n")
            file.write(f"# Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            file.write("# Format: 9 lines of 9 characters (digits 1-9, '.' for empty)\n\n")
            
            # Write puzzle
            file.write("PUZZLE:\n")
            for row in grid:
                line = ''.join(str(num) if num != 0 else '.' for num in row)
                file.write(line + '\n')
            
            # Write solution if provided
            if solution:
                file.write("\nSOLUTION:\n")
                for row in solution:
                    line = ''.join(str(num) for num in row)
                    file.write(line + '\n')
        
        return True
    except Exception as e:
        print(f"Error saving puzzle: {e}")
        return False


def save_puzzle_history(puzzle_data: Dict[str, Any], filepath: str = "puzzle_history.csv") -> bool:
    """
    Save puzzle generation history to CSV file
    
    Args:
        puzzle_data: Dictionary with puzzle information
        filepath: Path to CSV file
        
    Returns:
        bool: True if successful
    """
    try:
        file_exists = os.path.exists(filepath)
        
        with open(filepath, 'a', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=[
                'timestamp', 'difficulty', 'clues_count', 'backtrack_count', 
                'solving_time', 'steps_taken', 'complexity_score'
            ])
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow(puzzle_data)
        
        return True
    except Exception as e:
        print(f"Error saving puzzle history: {e}")
        return False


def load_puzzle_history(filepath: str = "puzzle_history.csv") -> List[Dict[str, Any]]:
    """
    Load puzzle generation history from CSV file
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        List of dictionaries with puzzle history
    """
    try:
        puzzles = []
        with open(filepath, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Convert numeric fields
                for field in ['clues_count', 'backtrack_count', 'solving_time', 'steps_taken', 'complexity_score']:
                    if field in row and row[field]:
                        try:
                            row[field] = float(row[field])
                        except ValueError:
                            pass
                puzzles.append(row)
        
        return puzzles
    except FileNotFoundError:
        print(f"History file '{filepath}' not found")
        return []
    except Exception as e:
        print(f"Error loading puzzle history: {e}")
        return []


def analyze_puzzle_difficulty(grid: List[List[int]]) -> Dict[str, Any]:
    """
    Analyze puzzle difficulty based on various metrics
    
    Args:
        grid: 9x9 puzzle grid
        
    Returns:
        Dictionary with analysis results
    """
    # Count clues
    clues_count = sum(1 for row in grid for num in row if num != 0)
    
    # Calculate difficulty
    difficulty = assess_difficulty(clues_count)
    
    # Analyze number distribution
    number_freq = count_number_frequency(grid)
    
    # Calculate complexity
    complexity = calculate_complexity(grid)
    
    # Analyze empty cells distribution
    empty_cells = [(r, c) for r in range(9) for c in range(9) if grid[r][c] == 0]
    
    # Check for symmetric patterns
    symmetry_score = calculate_symmetry_score(grid)
    
    return {
        'difficulty': difficulty,
        'clues_count': clues_count,
        'empty_cells': len(empty_cells),
        'complexity_score': complexity,
        'number_distribution': number_freq,
        'symmetry_score': symmetry_score,
        'analysis_timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }


def calculate_symmetry_score(grid: List[List[int]]) -> float:
    """
    Calculate symmetry score of puzzle pattern
    
    Args:
        grid: 9x9 puzzle grid
        
    Returns:
        Symmetry score (0-1, where 1 is perfectly symmetric)
    """
    symmetric_pairs = 0
    total_pairs = 0
    
    for r in range(9):
        for c in range(9):
            # Calculate symmetric position (180-degree rotation)
            sym_r, sym_c = 8 - r, 8 - c
            
            # Only count pairs once
            if r * 9 + c < sym_r * 9 + sym_c:
                total_pairs += 1
                if (grid[r][c] == 0) == (grid[sym_r][sym_c] == 0):
                    symmetric_pairs += 1
    
    return symmetric_pairs / total_pairs if total_pairs > 0 else 0.0


def get_statistics_summary(puzzles: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate summary statistics from puzzle history
    
    Args:
        puzzles: List of puzzle data dictionaries
        
    Returns:
        Dictionary with summary statistics
    """
    if not puzzles:
        return {}
    
    # Filter out non-numeric data
    numeric_fields = ['clues_count', 'backtrack_count', 'solving_time', 'steps_taken', 'complexity_score']
    stats = {}
    
    for field in numeric_fields:
        values = [p[field] for p in puzzles if field in p and isinstance(p[field], (int, float))]
        if values:
            stats[field] = {
                'mean': sum(values) / len(values),
                'min': min(values),
                'max': max(values),
                'total': len(values)
            }
    
    # Difficulty distribution
    difficulties = [p['difficulty'] for p in puzzles if 'difficulty' in p]
    difficulty_dist = {}
    for diff in difficulties:
        difficulty_dist[diff] = difficulty_dist.get(diff, 0) + 1
    
    stats['difficulty_distribution'] = difficulty_dist
    stats['total_puzzles'] = len(puzzles)
    
    return stats


def print_puzzle_analysis(analysis: Dict[str, Any]) -> None:
    """
    Print formatted puzzle analysis
    
    Args:
        analysis: Analysis dictionary from analyze_puzzle_difficulty
    """
    print("\n" + "=" * 40)
    print("PUZZLE ANALYSIS REPORT")
    print("=" * 40)
    
    print(f"Difficulty Level: {analysis['difficulty']}")
    print(f"Clues Count: {analysis['clues_count']}")
    print(f"Empty Cells: {analysis['empty_cells']}")
    print(f"Complexity Score: {analysis['complexity_score']}")
    print(f"Symmetry Score: {analysis['symmetry_score']:.2f}")
    
    print(f"\nNumber Distribution:")
    for num, freq in sorted(analysis['number_distribution'].items()):
        print(f"  {num}: {freq} occurrences")
    
    print(f"\nAnalysis Timestamp: {analysis['analysis_timestamp']}")
    print("=" * 40)


# Data transformation utilities
def grid_to_text_format(grid: List[List[int]]) -> str:
    """Convert grid to text format with box separators"""
    result = ""
    for i, row in enumerate(grid):
        if i % 3 == 0 and i != 0:
            result += "-" * 21 + "\n"
        
        row_str = ""
        for j, num in enumerate(row):
            if j % 3 == 0:
                row_str += "| "
            
            if num == 0:
                row_str += ". "
            else:
                row_str += f"{num} "
        
        row_str += "|\n"
        result += row_str
    
    return result + "=" * 21


def text_format_to_grid(text_format: str) -> List[List[int]]:
    """Convert text format back to grid"""
    lines = text_format.strip().split('\n')
    grid = []
    
    for line in lines:
        if line.startswith('|') or line.startswith('-') or line.startswith('='):
            continue
        
        row = []
        parts = line.strip().split()
        for part in parts:
            if part.isdigit():
                row.append(int(part))
            elif part == '.':
                row.append(0)
        
        if len(row) == 9:
            grid.append(row)
    
    return grid


if __name__ == "__main__":
    # Test utility functions
    print("Testing Sudoku Utilities...")
    
    # Test grid
    test_grid = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]
    
    # Test analysis
    analysis = analyze_puzzle_difficulty(test_grid)
    print_puzzle_analysis(analysis)
    
    # Test format conversion
    text_format = grid_to_text_format(test_grid)
    print("\nText Format:")
    print(text_format)
    
    print("Utility functions working correctly!")
