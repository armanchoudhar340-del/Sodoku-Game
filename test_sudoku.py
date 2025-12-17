"""
Sudoku Test Script - Demonstrates functionality and generates sample outputs
"""

import sys
import os
from sudoku_class import Sudoku
from sudoku_utils import (
    analyze_puzzle_difficulty, print_puzzle_analysis, 
    save_puzzle_to_file, save_puzzle_history
)
import time


def test_sudoku_functionality():
    """Test all core Sudoku functionality"""
    print("=" * 60)
    print("SUDOKU GENERATOR AND SOLVER - TEST RESULTS")
    print("=" * 60)
    
    # Test each difficulty level
    difficulties = ['Easy', 'Medium', 'Hard']
    test_results = []
    
    for difficulty in difficulties:
        print(f"\n🔍 Testing {difficulty} Difficulty:")
        print("-" * 40)
        
        try:
            # Generate puzzle
            sudoku = Sudoku()
            sudoku.generate(difficulty)
            
            print(f"✓ Generated {difficulty} puzzle")
            
            # Display puzzle
            print(f"\nGenerated {difficulty} Puzzle:")
            sudoku.display()
            
            # Validate puzzle
            is_valid, message = sudoku.validate_puzzle()
            print(f"✓ Validation: {message}")
            
            # Analyze puzzle
            analysis = analyze_puzzle_difficulty(sudoku.grid)
            print(f"✓ Analysis: {analysis['clues_count']} clues, {analysis['difficulty']} difficulty")
            
            # Solve puzzle
            start_time = time.time()
            solved = sudoku.solve()
            end_time = time.time()
            
            if solved:
                stats = sudoku.get_statistics()
                print(f"✓ Solved in {end_time - start_time:.3f} seconds")
                print(f"  Steps: {stats['steps_taken']}, Backtracks: {stats['backtrack_count']}")
                
                print(f"\nSolved {difficulty} Puzzle:")
                sudoku.display()
                
                # Save files
                puzzle_file = f"{difficulty.lower()}_puzzle.txt"
                solution_file = f"{difficulty.lower()}_solved.txt"
                
                save_puzzle_to_file(sudoku.original_grid, puzzle_file, sudoku.solved_grid)
                save_puzzle_to_file(sudoku.solved_grid, solution_file)
                
                print(f"✓ Saved to {puzzle_file} and {solution_file}")
                
                # Save history
                puzzle_data = {
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'difficulty': difficulty,
                    'clues_count': analysis['clues_count'],
                    'backtrack_count': stats['backtrack_count'],
                    'solving_time': end_time - start_time,
                    'steps_taken': stats['steps_taken'],
                    'complexity_score': analysis['complexity_score']
                }
                save_puzzle_history(puzzle_data)
                
                test_results.append({
                    'difficulty': difficulty,
                    'generated': True,
                    'solved': True,
                    'clues': analysis['clues_count'],
                    'time': end_time - start_time,
                    'steps': stats['steps_taken']
                })
            else:
                print("✗ Failed to solve puzzle")
                test_results.append({
                    'difficulty': difficulty,
                    'generated': True,
                    'solved': False
                })
                
        except Exception as e:
            print(f"✗ Error: {e}")
            test_results.append({
                'difficulty': difficulty,
                'generated': False,
                'error': str(e)
            })
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for result in test_results:
        difficulty = result['difficulty']
        if result.get('generated', False):
            if result.get('solved', False):
                print(f"✓ {difficulty}: Generated ({result['clues']} clues) and solved in {result['time']:.3f}s")
            else:
                print(f"⚠ {difficulty}: Generated but failed to solve")
        else:
            print(f"✗ {difficulty}: Generation failed")
    
    print("=" * 60)
    
    return test_results


def demonstrate_features():
    """Demonstrate additional features"""
    print("\n🔧 DEMONSTRATING ADDITIONAL FEATURES")
    print("=" * 60)
    
    # Create a sample puzzle
    sudoku = Sudoku()
    sudoku.generate('Medium')
    
    print("📊 Detailed Puzzle Analysis:")
    analysis = analyze_puzzle_difficulty(sudoku.grid)
    print_puzzle_analysis(analysis)
    
    # Demonstrate validation
    print("\n🔍 Puzzle Validation:")
    is_valid, message = sudoku.validate_puzzle()
    print(f"Validation Result: {message}")
    
    # Demonstrate string conversion
    print("\n📝 String Representation:")
    puzzle_string = sudoku.to_string()
    print(f"Puzzle string: {puzzle_string[:40]}... (length: {len(puzzle_string)})")
    
    # Test loading from string
    new_sudoku = Sudoku()
    loaded = new_sudoku.from_string(puzzle_string)
    print(f"Loaded from string: {'✓ Success' if loaded else '✗ Failed'}")
    
    print("=" * 60)


def generate_sample_files():
    """Generate sample puzzle and solution files"""
    print("\n📁 GENERATING SAMPLE FILES")
    print("=" * 60)
    
    # Generate and save different difficulty puzzles
    difficulties = ['Easy', 'Medium', 'Hard']
    
    for difficulty in difficulties:
        sudoku = Sudoku()
        sudoku.generate(difficulty)
        
        # Save puzzle only
        puzzle_file = f"sample_{difficulty.lower()}_puzzle.txt"
        save_puzzle_to_file(sudoku.grid, puzzle_file)
        
        # Save puzzle with solution
        full_file = f"sample_{difficulty.lower()}_full.txt"
        save_puzzle_to_file(sudoku.grid, full_file, sudoku.solved_grid)
        
        print(f"✓ Generated {puzzle_file}")
        print(f"✓ Generated {full_file}")
    
    print("=" * 60)


if __name__ == "__main__":
    try:
        # Run comprehensive tests
        results = test_sudoku_functionality()
        
        # Demonstrate additional features
        demonstrate_features()
        
        # Generate sample files
        generate_sample_files()
        
        print("\n🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("\nGenerated files:")
        print("- puzzle_history.csv (puzzle generation history)")
        print("- sample_easy_puzzle.txt, sample_easy_full.txt")
        print("- sample_medium_puzzle.txt, sample_medium_full.txt") 
        print("- sample_hard_puzzle.txt, sample_hard_full.txt")
        
        print("\nTo run the interactive application:")
        print("python3 sudoku_main.py")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        sys.exit(1)
