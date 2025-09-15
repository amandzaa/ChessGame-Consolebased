#!/usr/bin/env python3

import re
from typing import Optional, Tuple, List
from enum import Enum


class PieceColor(Enum):
    WHITE = "white"
    BLACK = "black"


class PieceType(Enum):
    PAWN = "P"
    ROOK = "R"
    KNIGHT = "N"
    BISHOP = "B"
    QUEEN = "Q"
    KING = "K"


class ChessPiece:
    
    def __init__(self, piece_type: PieceType, color: PieceColor):
        self.piece_type = piece_type
        self.color = color
        self.has_moved = False
    
    def __str__(self):
        symbol = self.piece_type.value
        return symbol if self.color == PieceColor.WHITE else symbol.lower()
    
    def __repr__(self):
        return f"{self.color.value} {self.piece_type.value}"


class ChessBoard:
    
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.current_player = PieceColor.WHITE
        self.game_over = False
        self.winner = None
        self._initialize_board()
    
    def _initialize_board(self):
        piece_order = [PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP, PieceType.QUEEN,
                      PieceType.KING, PieceType.BISHOP, PieceType.KNIGHT, PieceType.ROOK]
        
        for col, piece_type in enumerate(piece_order):
            self.board[0][col] = ChessPiece(piece_type, PieceColor.BLACK)
        
        for col in range(8):
            self.board[1][col] = ChessPiece(PieceType.PAWN, PieceColor.BLACK)
        
        for col in range(8):
            self.board[6][col] = ChessPiece(PieceType.PAWN, PieceColor.WHITE)
        
        for col, piece_type in enumerate(piece_order):
            self.board[7][col] = ChessPiece(piece_type, PieceColor.WHITE)
    
    def display_board(self):
        print("\n  " + " ".join([chr(97 + i) for i in range(8)]))  # a-h column labels
        print("  " + "-" * 15)
        
        for row in range(8):
            row_display = f"{8-row}|"
            for col in range(8):
                piece = self.board[row][col]
                if piece:
                    row_display += f"{piece} "
                else:
                    row_display += ". "
            row_display += f"|{8-row}"
            print(row_display)
        
        print("  " + "-" * 15)
        print("  " + " ".join([chr(97 + i) for i in range(8)]))
        print(f"\nCurrent player: {self.current_player.value.title()}")
        if self.game_over:
            print(f"Game Over! Winner: {self.winner.value.title()}")
    
    def parse_coordinate(self, coord: str) -> Optional[Tuple[int, int]]:
        coord = coord.strip().lower()
        
        if len(coord) == 2 and coord[0].isalpha() and coord[1].isdigit():
            col = ord(coord[0]) - ord('a')
            row = 8 - int(coord[1])
            if 0 <= row < 8 and 0 <= col < 8:
                return (row, col)
        
        if ',' in coord:
            try:
                parts = coord.split(',')
                if len(parts) == 2:
                    row, col = int(parts[0]), int(parts[1])
                    if 0 <= row < 8 and 0 <= col < 8:
                        return (row, col)
            except ValueError:
                pass
        
        return None
    
    def is_valid_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        
        if not (0 <= start_row < 8 and 0 <= start_col < 8 and 
                0 <= end_row < 8 and 0 <= end_col < 8):
            return False
        
        piece = self.board[start_row][start_col]
        target = self.board[end_row][end_col]
        
        if not piece:
            return False
        
        if piece.color != self.current_player:
            return False
        
        if target and target.color == piece.color:
            return False
        
        if start_pos == end_pos:
            return False
        
        return self._is_valid_piece_move(piece, start_pos, end_pos)
    
    def _is_valid_piece_move(self, piece: ChessPiece, start_pos: Tuple[int, int], 
                           end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        row_diff = end_row - start_row
        col_diff = end_col - start_col
        
        if piece.piece_type == PieceType.PAWN:
            return self._is_valid_pawn_move(piece, start_pos, end_pos)
        elif piece.piece_type == PieceType.ROOK:
            return self._is_valid_rook_move(start_pos, end_pos)
        elif piece.piece_type == PieceType.KNIGHT:
            return self._is_valid_knight_move(start_pos, end_pos)
        elif piece.piece_type == PieceType.BISHOP:
            return self._is_valid_bishop_move(start_pos, end_pos)
        elif piece.piece_type == PieceType.QUEEN:
            return (self._is_valid_rook_move(start_pos, end_pos) or 
                   self._is_valid_bishop_move(start_pos, end_pos))
        elif piece.piece_type == PieceType.KING:
            return self._is_valid_king_move(start_pos, end_pos)
        
        return False
    
    def _is_valid_pawn_move(self, piece: ChessPiece, start_pos: Tuple[int, int], 
                          end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        target = self.board[end_row][end_col]
        
        direction = -1 if piece.color == PieceColor.WHITE else 1
        row_diff = end_row - start_row
        col_diff = abs(end_col - start_col)
        
        # Forward move
        if col_diff == 0 and not target:
            if row_diff == direction:  # One square forward
                return True
            elif row_diff == 2 * direction and not piece.has_moved:  # Two squares from start
                return True
        
        # Capture move
        elif col_diff == 1 and row_diff == direction and target:
            return True
        
        return False
    
    def _is_valid_rook_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        
        if start_row != end_row and start_col != end_col:
            return False
        
        return self._is_path_clear(start_pos, end_pos)
    
    def _is_valid_knight_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        row_diff = abs(end_row - start_row)
        col_diff = abs(end_col - start_col)
        
        return (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)
    
    def _is_valid_bishop_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        row_diff = abs(end_row - start_row)
        col_diff = abs(end_col - start_col)
        
        if row_diff != col_diff:
            return False
        
        return self._is_path_clear(start_pos, end_pos)
    
    def _is_valid_king_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        row_diff = abs(end_row - start_row)
        col_diff = abs(end_col - start_col)
        
        return row_diff <= 1 and col_diff <= 1
    
    def _is_path_clear(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        
        row_step = 0 if start_row == end_row else (1 if end_row > start_row else -1)
        col_step = 0 if start_col == end_col else (1 if end_col > start_col else -1)
        
        current_row = start_row + row_step
        current_col = start_col + col_step
        
        while (current_row, current_col) != (end_row, end_col):
            if self.board[current_row][current_col]:
                return False
            current_row += row_step
            current_col += col_step
        
        return True
    
    def make_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]) -> bool:
        if not self.is_valid_move(start_pos, end_pos):
            return False
        
        start_row, start_col = start_pos
        end_row, end_col = end_pos
        
        piece = self.board[start_row][start_col]
        captured_piece = self.board[end_row][end_col]
        
        if captured_piece and captured_piece.piece_type == PieceType.KING:
            self.game_over = True
            self.winner = self.current_player
        
        self.board[end_row][end_col] = piece
        self.board[start_row][start_col] = None
        piece.has_moved = True
        
        self.current_player = (PieceColor.BLACK if self.current_player == PieceColor.WHITE 
                              else PieceColor.WHITE)
        
        return True
    
    def get_piece_at(self, row: int, col: int) -> Optional[ChessPiece]:
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None


class ChessGame:
    def __init__(self):
        self.board = ChessBoard()
    
    def parse_move_input(self, move_input: str) -> Optional[Tuple[Tuple[int, int], Tuple[int, int]]]:
        move_input = move_input.strip()
        patterns = [
            r'^([a-h][1-8])\s+([a-h][1-8])$',
            r'^([a-h][1-8]),([a-h][1-8])$',
            r'^([a-h][1-8])\s+to\s+([a-h][1-8])$',
            r'^(\d,\d)\s+(\d,\d)$',
            r'^(\d,\d),(\d,\d)$'
        ]
        
        for pattern in patterns:
            match = re.match(pattern, move_input.lower())
            if match:
                start_str, end_str = match.groups()
                start_pos = self.board.parse_coordinate(start_str)
                end_pos = self.board.parse_coordinate(end_str)
                
                if start_pos and end_pos:
                    return (start_pos, end_pos)
        
        return None
    
    def play(self):
        print("Welcome to Console Chess!")
        print("Input format examples:")
        print("  Algebraic: 'a2 a4' or 'e7 e5'")
        print("  Numeric: '6,0 4,0' or '1,4 3,4'")
        print("  Type 'quit' to exit, 'help' for help")
        
        while not self.board.game_over:
            self.board.display_board()
            
            try:
                move_input = input(f"\n{self.board.current_player.value.title()}'s turn. Enter move: ").strip()
                
                if move_input.lower() in ['quit', 'exit', 'q']:
                    print("Thanks for playing!")
                    break
                
                if move_input.lower() in ['help', 'h']:
                    self.show_help()
                    continue
                
                parsed_move = self.parse_move_input(move_input)
                if not parsed_move:
                    print("Invalid input format. Try 'a2 a4' or '6,0 4,0'")
                    continue
                
                start_pos, end_pos = parsed_move
                
                if self.board.make_move(start_pos, end_pos):
                    if self.board.game_over:
                        self.board.display_board()
                        print(f"\nCongratulations! {self.board.winner.value.title()} wins!")
                else:
                    print("Invalid move! Please try again.")
                    
            except KeyboardInterrupt:
                print("\nGame interrupted. Thanks for playing!")
                break
            except Exception as e:
                print(f"An error occurred: {e}")
                print("Please try again.")
    
    def show_help(self):
        print("\n=== CHESS GAME HELP ===")
        print("Input formats:")
        print("  'a2 a4' - Move from a2 to a4 (algebraic notation)")
        print("  '6,0 4,0' - Move from row 6, col 0 to row 4, col 0 (numeric)")
        print("\nPiece symbols:")
        print("  P/p = Pawn, R/r = Rook, N/n = Knight")
        print("  B/b = Bishop, Q/q = Queen, K/k = King")
        print("  Uppercase = White pieces, Lowercase = Black pieces")
        print("\nCommands:")
        print("  'help' or 'h' - Show this help")
        print("  'quit' or 'q' - Exit game")
        print("======================\n")


if __name__ == "__main__":
    game = ChessGame()
    game.play()