"""
Sudoku Class - Core implementation of Sudoku generation and solving
Implements backtracking algorithm and puzzle generation with difficulty levels
"""

import random
import copy
from typing import List, Tuple, Optional


class Sudoku:
    """Sudoku class with puzzle generation, solving, and validation capabilities"""
    
    def __init__(self, grid: Optional[List[List[int]]] = None):
        """
        Initialize Sudoku grid
        
        Args:
            grid: 9x9 grid (None for empty grid)
        """
        if grid is None:
            self.grid = [[0 for _ in range(9)] for _ in range(9)]
        else:
            self.grid = copy.deepcopy(grid)
        self.solved_grid = None
        self.original_grid = None
        self.solving_stats = {
            'backtrack_count': 0,
            'solving_time': 0,
            'steps_taken': 0
        }
    
    def is_valid(self, num: int, row: int, col: int) -> bool:
        """
        Check if a number can be placed at given position
        
        Args:
            num: Number to place (1-9)
            row: Row index (0-8)
            col: Column index (0-8)
            
        Returns:
            bool: True if valid placement, False otherwise
        """
        # Check row
        for c in range(9):
            if self.grid[row][c] == num:
                return False
        
        # Check column
        for r in range(9):
            if self.grid[r][col] == num:
                return False
        
        # Check 3x3 subgrid
        start_row, start_col = 3 * (row // 3), 3 * (col // 3)
        for r in range(start_row, start_row + 3):
            for c in range(start_col, start_col + 3):
                if self.grid[r][c] == num:
                    return False
        
        return True
    
    def find_empty_cell(self) -> Optional[Tuple[int, int]]:
        """
        Find the next empty cell in the grid
        
        Returns:
            Tuple of (row, col) or None if grid is full
        """
        for row in range(9):
            for col in range(9):
                if self.grid[row][col] == 0:
                    return (row, col)
        return None
    
    def solve(self) -> bool:
        """
        Solve the Sudoku puzzle using backtracking algorithm
        
        Returns:
            bool: True if solvable, False otherwise
        """
        empty_cell = self.find_empty_cell()
        
        if not empty_cell:
            return True  # Puzzle solved
        
        row, col = empty_cell
        
        for num in range(1, 10):
            if self.is_valid(num, row, col):
                self.grid[row][col] = num
                self.solving_stats['steps_taken'] += 1
                
                if self.solve():
                    return True
                
                # Backtrack
                self.grid[row][col] = 0
                self.solving_stats['backtrack_count'] += 1
        
        return False
    
    def generate_complete_grid(self) -> bool:
        """
        Generate a complete valid Sudoku grid
        
        Returns:
            bool: True if successful
        """
        empty_cell = self.find_empty_cell()
        
        if not empty_cell:
            return True  # Grid complete
        
        row, col = empty_cell
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        for num in numbers:
            if self.is_valid(num, row, col):
                self.grid[row][col] = num
                
                if self.generate_complete_grid():
                    return True
                
                self.grid[row][col] = 0
        
        return False
    
    def remove_numbers_for_difficulty(self, difficulty: str) -> None:
        """
        Remove numbers to create puzzle of specified difficulty
        
        Args:
            difficulty: 'Easy', 'Medium', or 'Hard'
        """
        # Difficulty levels based on number of clues
        clues_map = {
            'Easy': random.randint(35, 40),
            'Medium': random.randint(25, 34),
            'Hard': random.randint(17, 24)
        }
        
        target_clues = clues_map.get(difficulty, 35)
        cells_to_remove = 81 - target_clues
        
        # Get all cell positions
        cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(cells)
        
        removed = 0
        for row, col in cells:
            if removed >= cells_to_remove:
                break
            
            backup = self.grid[row][col]
            self.grid[row][col] = 0
            
            # Check if puzzle still has unique solution
            test_grid = copy.deepcopy(self.grid)
            test_sudoku = Sudoku(test_grid)
            
            if test_sudoku.solve():
                # Count solutions (should be exactly 1)
                solutions = self.count_solutions(self.grid, limit=2)
                if solutions == 1:
                    removed += 1
                else:
                    self.grid[row][col] = backup  # Restore if multiple solutions
            else:
                self.grid[row][col] = backup  # Restore if unsolvable
    
    def count_solutions(self, grid: List[List[int]], limit: int = 1) -> int:
        """
        Count number of solutions for a given grid
        
        Args:
            grid: 9x9 grid to check
            limit: Maximum number of solutions to count
            
        Returns:
            Number of solutions found (up to limit)
        """
        temp_sudoku = Sudoku(grid)
        return temp_sudoku._count_solutions_recursive(limit)
    
    def _count_solutions_recursive(self, limit: int) -> int:
        """Helper method to count solutions recursively"""
        empty_cell = self.find_empty_cell()
        
        if not empty_cell:
            return 1  # Found a solution
        
        if limit <= 0:
            return limit  # Reached limit
        
        row, col = empty_cell
        solutions = 0
        
        for num in range(1, 10):
            if self.is_valid(num, row, col):
                self.grid[row][col] = num
                solutions += self._count_solutions_recursive(limit - solutions)
                self.grid[row][col] = 0
                
                if solutions >= limit:
                    break
        
        return solutions
    
    def generate(self, difficulty: str = 'Medium') -> None:
        """
        Generate a new Sudoku puzzle of specified difficulty
        
        Args:
            difficulty: 'Easy', 'Medium', or 'Hard'
        """
        # Generate complete grid
        self.grid = [[0 for _ in range(9)] for _ in range(9)]
        if not self.generate_complete_grid():
            raise RuntimeError("Failed to generate complete Sudoku grid")
        
        # Store solved version
        self.solved_grid = copy.deepcopy(self.grid)
        
        # Remove numbers to create puzzle
        self.remove_numbers_for_difficulty(difficulty)
        
        # Store original puzzle
        self.original_grid = copy.deepcopy(self.grid)
    
    def display(self) -> None:
        """Print Sudoku grid in readable format"""
        print("\n" + "=" * 21)
        for i, row in enumerate(self.grid):
            if i % 3 == 0 and i != 0:
                print("-" * 21)
            
            row_str = ""
            for j, num in enumerate(row):
                if j % 3 == 0:
                    row_str += "| "
                
                if num == 0:
                    row_str += ". "
                else:
                    row_str += f"{num} "
            
            row_str += "|"
            print(row_str)
        
        print("=" * 21 + "\n")
    
    def to_string(self) -> str:
        """
        Convert grid to string representation
        
        Returns:
            String representation of the grid
        """
        result = ""
        for row in self.grid:
            for num in row:
                if num == 0:
                    result += "."
                else:
                    result += str(num)
        return result
    
    def from_string(self, puzzle_str: str) -> bool:
        """
        Load puzzle from string representation
        
        Args:
            puzzle_str: 81-character string with numbers and dots
            
        Returns:
            bool: True if successful
        """
        if len(puzzle_str) != 81:
            return False
        
        for i, char in enumerate(puzzle_str):
            row, col = divmod(i, 9)
            if char == '.':
                self.grid[row][col] = 0
            elif char.isdigit() and 1 <= int(char) <= 9:
                self.grid[row][col] = int(char)
            else:
                return False
        
        return True
    
    def is_solved(self) -> bool:
        """
        Check if current grid is completely solved
        
        Returns:
            bool: True if solved
        """
        # Check if all cells are filled
        for row in self.grid:
            if 0 in row:
                return False
        
        # Check if solution is valid
        for row in range(9):
            for col in range(9):
                if not self.is_valid(self.grid[row][col], row, col):
                    return False
        
        return True
    
    def validate_puzzle(self) -> Tuple[bool, str]:
        """
        Validate if current puzzle is valid and solvable
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check for duplicates in rows, columns, and subgrids
        for row in range(9):
            seen = set()
            for col in range(9):
                num = self.grid[row][col]
                if num != 0:
                    if num in seen:
                        return False, f"Duplicate {num} in row {row + 1}"
                    seen.add(num)
        
        for col in range(9):
            seen = set()
            for row in range(9):
                num = self.grid[row][col]
                if num != 0:
                    if num in seen:
                        return False, f"Duplicate {num} in column {col + 1}"
                    seen.add(num)
        
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                seen = set()
                for r in range(box_row, box_row + 3):
                    for c in range(box_col, box_col + 3):
                        num = self.grid[r][c]
                        if num != 0:
                            if num in seen:
                                return False, f"Duplicate {num} in 3x3 box starting at ({box_row + 1}, {box_col + 1})"
                            seen.add(num)
        
        return True, "Valid puzzle"
    
    def get_statistics(self) -> dict:
        """
        Get solving statistics
        
        Returns:
            Dictionary with solving statistics
        """
        return {
            'backtrack_count': self.solving_stats['backtrack_count'],
            'steps_taken': self.solving_stats['steps_taken'],
            'difficulty': self._calculate_difficulty(),
            'clues_count': self._count_clues()
        }
    
    def _calculate_difficulty(self) -> str:
        """Calculate difficulty based on number of clues"""
        clues = self._count_clues()
        if clues >= 35:
            return 'Easy'
        elif clues >= 25:
            return 'Medium'
        else:
            return 'Hard'
    
    def _count_clues(self) -> int:
        """Count number of non-empty cells"""
        return sum(1 for row in self.grid for num in row if num != 0)


if __name__ == "__main__":
    # Test the Sudoku class
    print("Testing Sudoku Class...")
    
    # Create and generate a puzzle
    sudoku = Sudoku()
    sudoku.generate('Medium')
    
    print("Generated Puzzle:")
    sudoku.display()
    
    print("Solving puzzle...")
    if sudoku.solve():
        print("Puzzle solved successfully!")
        print("Solved Puzzle:")
        sudoku.display()
    else:
        print("Failed to solve puzzle.")
    
    print("Statistics:", sudoku.get_statistics())
