"""
Sudoku Main Interface - Menu-driven application for Sudoku generation and solving
Provides comprehensive interface for all Sudoku operations
"""

import os
import sys
from typing import List, Optional
import time

# Import our custom modules
from sudoku_class import Sudoku
from sudoku_utils import (
    display_progress, validate_difficulty, analyze_puzzle_difficulty,
    print_puzzle_analysis, save_puzzle_to_file, load_puzzle_from_file,
    save_puzzle_history, load_puzzle_history, get_statistics_summary,
    format_grid_row, flatten_grid
)


class SudokuApp:
    """Main application class for Sudoku operations"""
    
    def __init__(self):
        """Initialize the Sudoku application"""
        self.current_sudoku: Optional[Sudoku] = None
        self.puzzle_history: List[dict] = []
        self.load_history()
    
    def load_history(self) -> None:
        """Load puzzle history from CSV file"""
        self.puzzle_history = load_puzzle_history()
    
    def save_history(self) -> None:
        """Save puzzle history to CSV file"""
        for puzzle_data in self.puzzle_history:
            save_puzzle_history(puzzle_data)
    
    def clear_screen(self) -> None:
        """Clear the console screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_welcome(self) -> None:
        """Display welcome message"""
        print("\n" + "=" * 50)
        print("        SUDOKU GENERATOR AND SOLVER")
        print("=" * 50)
        print("A comprehensive Sudoku application with generation,")
        print("solving, and analysis capabilities.")
        print("=" * 50)
    
    def display_menu(self) -> None:
        """Display main menu options"""
        print("\nMAIN MENU:")
        print("-" * 30)
        print("1. Generate New Puzzle")
        print("2. Solve Existing Puzzle")
        print("3. Load Puzzle from File")
        print("4. Save Current Puzzle")
        print("5. Analyze Current Puzzle")
        print("6. View Puzzle History")
        print("7. Statistics & Analysis")
        print("8. Test All Difficulties")
        print("9. Help & Instructions")
        print("0. Exit")
        print("-" * 30)
    
    def get_user_choice(self) -> str:
        """Get and validate user choice"""
        while True:
            try:
                choice = input("\nEnter your choice (0-9): ").strip()
                if choice in [str(i) for i in range(10)]:
                    return choice
                else:
                    print("Invalid choice. Please enter a number between 0-9.")
            except KeyboardInterrupt:
                print("\n\nExiting application...")
                sys.exit(0)
            except Exception as e:
                print(f"Error reading input: {e}")
    
    @display_progress("Generating")
    @validate_difficulty
    def generate_new_puzzle(self, difficulty: str = 'Medium') -> None:
        """Generate a new puzzle of specified difficulty"""
        self.current_sudoku = Sudoku()
        self.current_sudoku.generate(difficulty)
        
        # Save statistics
        stats = self.current_sudoku.get_statistics()
        puzzle_data = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'difficulty': difficulty,
            'clues_count': stats['clues_count'],
            'backtrack_count': stats['backtrack_count'],
            'solving_time': 0,  # Will be updated when solved
            'steps_taken': 0,   # Will be updated when solved
            'complexity_score': stats['clues_count']  # Simplified for now
        }
        self.puzzle_history.append(puzzle_data)
    
    def display_puzzle_menu(self) -> None:
        """Display puzzle-specific menu"""
        print("\nPUZZLE OPERATIONS:")
        print("-" * 30)
        print("1. Display Puzzle")
        print("2. Solve Puzzle")
        print("3. Validate Puzzle")
        print("4. Get Statistics")
        print("5. Save Puzzle to File")
        print("6. Analyze Puzzle")
        print("7. Back to Main Menu")
        print("-" * 30)
    
    def handle_puzzle_menu(self) -> None:
        """Handle puzzle-specific operations"""
        if not self.current_sudoku:
            print("No puzzle loaded. Please generate or load a puzzle first.")
            return
        
        while True:
            self.display_puzzle_menu()
            choice = self.get_user_choice()
            
            if choice == '1':
                self.display_current_puzzle()
            elif choice == '2':
                self.solve_current_puzzle()
            elif choice == '3':
                self.validate_current_puzzle()
            elif choice == '4':
                self.display_puzzle_statistics()
            elif choice == '5':
                self.save_current_puzzle()
            elif choice == '6':
                self.analyze_current_puzzle()
            elif choice == '7':
                break
            else:
                print("Invalid choice. Please try again.")
    
    def display_current_puzzle(self) -> None:
        """Display the current puzzle"""
        if not self.current_sudoku:
            print("No puzzle loaded.")
            return
        
        print("\nCURRENT PUZZLE:")
        self.current_sudoku.display()
    
    @display_progress("Solving")
    def solve_current_puzzle(self) -> None:
        """Solve the current puzzle"""
        if not self.current_sudoku:
            print("No puzzle loaded.")
            return
        
        # Store start time for statistics
        start_time = time.time()
        
        if self.current_sudoku.solve():
            end_time = time.time()
            solving_time = end_time - start_time
            
            print("Sudoku solved successfully!")
            
            # Update statistics
            stats = self.current_sudoku.get_statistics()
            if self.puzzle_history:
                self.puzzle_history[-1]['solving_time'] = solving_time
                self.puzzle_history[-1]['steps_taken'] = stats['steps_taken']
                self.puzzle_history[-1]['backtrack_count'] = stats['backtrack_count']
            
            print("\nSOLVED PUZZLE:")
            self.current_sudoku.display()
            
            # Show solving statistics
            print("SOLVING STATISTICS:")
            print(f"Steps taken: {stats['steps_taken']}")
            print(f"Backtrack operations: {stats['backtrack_count']}")
            print(f"Solving time: {solving_time:.3f} seconds")
        else:
            print("Failed to solve puzzle. The puzzle may be invalid or unsolvable.")
    
    def validate_current_puzzle(self) -> None:
        """Validate the current puzzle"""
        if not self.current_sudoku:
            print("No puzzle loaded.")
            return
        
        is_valid, message = self.current_sudoku.validate_puzzle()
        
        print(f"\nPUZZLE VALIDATION:")
        print(f"Status: {'✓ VALID' if is_valid else '✗ INVALID'}")
        print(f"Message: {message}")
        
        if is_valid:
            clues = self.current_sudoku._count_clues()
            difficulty = self.current_sudoku._calculate_difficulty()
            print(f"Clues count: {clues}")
            print(f"Estimated difficulty: {difficulty}")
    
    def display_puzzle_statistics(self) -> None:
        """Display statistics for current puzzle"""
        if not self.current_sudoku:
            print("No puzzle loaded.")
            return
        
        stats = self.current_sudoku.get_statistics()
        
        print("\nPUZZLE STATISTICS:")
        print("-" * 30)
        print(f"Difficulty: {stats['difficulty']}")
        print(f"Clues count: {stats['clues_count']}")
        print(f"Empty cells: {81 - stats['clues_count']}")
        
        if stats['backtrack_count'] > 0 or stats['steps_taken'] > 0:
            print(f"Backtrack count: {stats['backtrack_count']}")
            print(f"Steps taken: {stats['steps_taken']}")
        else:
            print("Puzzle not yet solved.")
    
    def save_current_puzzle(self) -> None:
        """Save current puzzle to file"""
        if not self.current_sudoku:
            print("No puzzle loaded.")
            return
        
        filename = input("Enter filename (default: puzzle.txt): ").strip()
        if not filename:
            filename = "puzzle.txt"
        
        # Add .txt extension if not present
        if not filename.endswith('.txt'):
            filename += '.txt'
        
        solution = self.current_sudoku.solved_grid if self.current_sudoku.solved_grid else None
        success = save_puzzle_to_file(self.current_sudoku.grid, filename, solution)
        
        if success:
            print(f"Puzzle saved to {filename}")
        else:
            print("Failed to save puzzle.")
    
    def analyze_current_puzzle(self) -> None:
        """Analyze current puzzle difficulty and characteristics"""
        if not self.current_sudoku:
            print("No puzzle loaded.")
            return
        
        analysis = analyze_puzzle_difficulty(self.current_sudoku.grid)
        print_puzzle_analysis(analysis)
    
    def load_puzzle_from_file(self) -> None:
        """Load puzzle from file"""
        filename = input("Enter filename to load: ").strip()
        
        if not filename:
            print("No filename provided.")
            return
        
        grid = load_puzzle_from_file(filename)
        if grid and len(grid) == 9:
            self.current_sudoku = Sudoku(grid)
            print(f"Puzzle loaded from {filename}")
            print("\nLOADED PUZZLE:")
            self.current_sudoku.display()
        else:
            print("Failed to load puzzle. Please check the file format.")
    
    def view_puzzle_history(self) -> None:
        """View puzzle generation history"""
        if not self.puzzle_history:
            print("No puzzle history available.")
            return
        
        print("\nPUZZLE HISTORY:")
        print("-" * 50)
        print(f"{'Timestamp':<20} {'Difficulty':<10} {'Clues':<6} {'Steps':<6}")
        print("-" * 50)
        
        for puzzle in self.puzzle_history[-10:]:  # Show last 10
            timestamp = puzzle['timestamp'][:16]  # Trim to YYYY-MM-DD HH:MM
            difficulty = puzzle['difficulty']
            clues = puzzle['clues_count']
            steps = puzzle.get('steps_taken', 0)
            print(f"{timestamp:<20} {difficulty:<10} {clues:<6} {steps:<6}")
        
        print("-" * 50)
    
    def display_statistics(self) -> None:
        """Display comprehensive statistics"""
        if not self.puzzle_history:
            print("No statistics available. Generate some puzzles first.")
            return
        
        stats = get_statistics_summary(self.puzzle_history)
        
        print("\nCOMPREHENSIVE STATISTICS:")
        print("=" * 40)
        print(f"Total puzzles generated: {stats.get('total_puzzles', 0)}")
        
        if 'difficulty_distribution' in stats:
            print(f"\nDifficulty Distribution:")
            for difficulty, count in stats['difficulty_distribution'].items():
                print(f"  {difficulty}: {count} puzzles")
        
        numeric_fields = ['clues_count', 'backtrack_count', 'solving_time', 'steps_taken']
        for field in numeric_fields:
            if field in stats:
                field_stats = stats[field]
                field_name = field.replace('_', ' ').title()
                print(f"\n{field_name}:")
                print(f"  Average: {field_stats['mean']:.2f}")
                print(f"  Minimum: {field_stats['min']:.2f}")
                print(f"  Maximum: {field_stats['max']:.2f}")
        
        print("=" * 40)
    
    def test_all_difficulties(self) -> None:
        """Test generation and solving for all difficulty levels"""
        print("\nTESTING ALL DIFFICULTY LEVELS:")
        print("-" * 40)
        
        difficulties = ['Easy', 'Medium', 'Hard']
        results = {}
        
        for difficulty in difficulties:
            print(f"\nTesting {difficulty} puzzles...")
            
            try:
                # Generate puzzle
                self.current_sudoku = Sudoku()
                self.current_sudoku.generate(difficulty)
                
                print(f"Generated {difficulty} puzzle:")
                self.current_sudoku.display()
                
                # Solve puzzle
                start_time = time.time()
                solved = self.current_sudoku.solve()
                end_time = time.time()
                
                if solved:
                    stats = self.current_sudoku.get_statistics()
                    results[difficulty] = {
                        'generated': True,
                        'solved': True,
                        'clues': stats['clues_count'],
                        'steps': stats['steps_taken'],
                        'backtracks': stats['backtrack_count'],
                        'time': end_time - start_time
                    }
                    
                    print(f"Solved in {end_time - start_time:.3f} seconds")
                    print(f"Steps: {stats['steps_taken']}, Backtracks: {stats['backtrack_count']}")
                else:
                    results[difficulty] = {'generated': True, 'solved': False}
                    print("Failed to solve puzzle")
                
            except Exception as e:
                results[difficulty] = {'generated': False, 'error': str(e)}
                print(f"Error: {e}")
        
        # Summary
        print("\n" + "=" * 40)
        print("TEST SUMMARY:")
        print("=" * 40)
        for difficulty, result in results.items():
            if result.get('generated', False):
                if result.get('solved', False):
                    print(f"{difficulty}: ✓ Generated and solved ({result['clues']} clues, {result['steps']} steps)")
                else:
                    print(f"{difficulty}: ✓ Generated but failed to solve")
            else:
                print(f"{difficulty}: ✗ Generation failed")
        print("=" * 40)
    
    def display_help(self) -> None:
        """Display help and instructions"""
        print("\nHELP & INSTRUCTIONS:")
        print("=" * 50)
        print("""
SUDOKU GAME RULES:
- Fill each row with numbers 1-9 (no duplicates)
- Fill each column with numbers 1-9 (no duplicates)  
- Fill each 3x3 subgrid with numbers 1-9 (no duplicates)

DIFFICULTY LEVELS:
- Easy: 35-40 pre-filled numbers (beginner friendly)
- Medium: 25-34 pre-filled numbers (moderate challenge)
- Hard: 17-24 pre-filled numbers (expert level)

FEATURES:
- Generate puzzles with different difficulty levels
- Solve puzzles using backtracking algorithm
- Validate puzzle correctness
- Analyze puzzle characteristics
- Save/load puzzles from files
- View generation and solving statistics

NAVIGATION:
- Use number keys (1-9) to select menu options
- Use 0 to exit the application
- Follow on-screen prompts for specific operations

FILE FORMATS:
- Puzzle files use '.' for empty cells and digits 1-9 for clues
- Each line represents one row of the 9x9 grid
- Solutions can be included in the same file
        """)
        print("=" * 50)
    
    def run(self) -> None:
        """Run the main application loop"""
        self.clear_screen()
        self.display_welcome()
        
        try:
            while True:
                self.display_menu()
                choice = self.get_user_choice()
                
                if choice == '0':
                    print("\nThank you for using Sudoku Generator and Solver!")
                    print("Goodbye!")
                    break
                elif choice == '1':
                    self.handle_generate_menu()
                elif choice == '2':
                    if self.current_sudoku:
                        self.solve_current_puzzle()
                    else:
                        print("No puzzle loaded. Please generate or load a puzzle first.")
                elif choice == '3':
                    self.load_puzzle_from_file()
                elif choice == '4':
                    self.save_current_puzzle()
                elif choice == '5':
                    self.analyze_current_puzzle()
                elif choice == '6':
                    self.view_puzzle_history()
                elif choice == '7':
                    self.display_statistics()
                elif choice == '8':
                    self.test_all_difficulties()
                elif choice == '9':
                    self.display_help()
                else:
                    print("Invalid choice. Please try again.")
                
                if choice != '0':
                    input("\nPress Enter to continue...")
                    self.clear_screen()
        
        except KeyboardInterrupt:
            print("\n\nExiting application...")
        except Exception as e:
            print(f"An error occurred: {e}")
        finally:
            # Save history before exiting
            self.save_history()
    
    def handle_generate_menu(self) -> None:
        """Handle puzzle generation submenu"""
        print("\nGENERATE NEW PUZZLE:")
        print("-" * 30)
        print("1. Easy (35-40 clues)")
        print("2. Medium (25-34 clues)")
        print("3. Hard (17-24 clues)")
        print("4. Custom difficulty")
        print("5. Back to main menu")
        print("-" * 30)
        
        choice = self.get_user_choice()
        
        if choice == '1':
            self.generate_new_puzzle('Easy')
        elif choice == '2':
            self.generate_new_puzzle('Medium')
        elif choice == '3':
            self.generate_new_puzzle('Hard')
        elif choice == '4':
            custom_clues = input("Enter number of clues (17-40): ").strip()
            try:
                clues = int(custom_clues)
                if 17 <= clues <= 40:
                    # Generate and then adjust if needed
                    difficulty = 'Medium'
                    if clues >= 35:
                        difficulty = 'Easy'
                    elif clues <= 24:
                        difficulty = 'Hard'
                    
                    self.generate_new_puzzle(difficulty)
                    print(f"Generated puzzle with {self.current_sudoku._count_clues()} clues")
                else:
                    print("Invalid number of clues. Must be between 17 and 40.")
            except ValueError:
                print("Invalid input. Please enter a number.")
        elif choice == '5':
            return
        else:
            print("Invalid choice. Please try again.")
        
        if choice in ['1', '2', '3', '4'] and self.current_sudoku:
            print("\nGENERATED PUZZLE:")
            self.current_sudoku.display()


def main():
    """Main function to start the application"""
    try:
        app = SudokuApp()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
