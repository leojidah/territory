from territory_game import *
from ai_player import GameWithAI
import os
import time

class GameWithAIUI:
    def __init__(self, ai_difficulty: str = "medium"):
        self.game_ai = GameWithAI(ai_difficulty)
        self.game = self.game_ai.game
        self.symbols = {
            CardType.TERRITORY: "T",
            CardType.FORTRESS: "F", 
            CardType.BRIDGE: "B",
            CardType.CROWN: "C"
        }
        self.player_colors = {
            Player.PLAYER1: "1",
            Player.PLAYER2: "2"
        }
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_board(self):
        print("\n   ", end="")
        for col in range(self.game.board.size):
            print(f" {col} ", end="")
        print()
        
        for row in range(self.game.board.size):
            print(f" {row} ", end="")
            for col in range(self.game.board.size):
                pos = Position(row, col)
                tile = self.game.board.get_tile(pos)
                
                if tile.card:
                    symbol = self.symbols[tile.card.card_type]
                    player_num = self.player_colors[tile.card.player]
                    print(f"[{symbol}{player_num}]", end="")
                elif tile.controlled_by:
                    player_num = self.player_colors[tile.controlled_by]
                    print(f" {player_num} ", end="")
                else:
                    print(" . ", end="")
            print()
    
    def display_player_info(self):
        print(f"\n=== TERRITORY GAME vs AI ===")
        print(f"Current Player: {'You' if self.game.current_player == Player.PLAYER1 else 'AI'}")
        
        for player, state in self.game.player_states.items():
            player_name = "You" if player == Player.PLAYER1 else "AI"
            print(f"\n{player_name}:")
            print(f"  Territory Count: {len(state.controlled_territories)}")
            print(f"  Score: {state.score}")
            print(f"  Cards in Hand: {len(state.hand)}")
            print(f"  Cards in Deck: {self.game.decks[player].cards_remaining()}")
    
    def display_hand(self):
        if self.game.current_player == Player.PLAYER1:
            current_state = self.game.get_current_player_state()
            print(f"\nYour Hand:")
            for i, card in enumerate(current_state.hand):
                print(f"  {i}: {card.card_type.value.title()}")
    
    def get_card_choice(self) -> Optional[Card]:
        current_state = self.game.get_current_player_state()
        if not current_state.hand:
            return None
        
        while True:
            try:
                choice = input(f"\nChoose card (0-{len(current_state.hand)-1}): ")
                index = int(choice)
                if 0 <= index < len(current_state.hand):
                    return current_state.hand[index]
                else:
                    print("Invalid choice. Try again.")
            except ValueError:
                print("Please enter a number.")
    
    def get_position_choice(self) -> Optional[Position]:
        while True:
            try:
                pos_input = input("Enter position (row,col): ")
                row, col = map(int, pos_input.split(','))
                return Position(row, col)
            except ValueError:
                print("Invalid format. Use row,col (e.g., 3,4)")
    
    def display_legal_moves(self, card: Card):
        legal_positions = self.game.get_legal_placements(card)
        if legal_positions:
            print(f"\nLegal positions for {card.card_type.value}:")
            for pos in legal_positions[:10]:
                print(f"  ({pos.row},{pos.col})")
            if len(legal_positions) > 10:
                print(f"  ... and {len(legal_positions) - 10} more")
        else:
            print(f"\nNo legal positions for {card.card_type.value}")
    
    def play_human_turn(self):
        current_state = self.game.get_current_player_state()
        if not current_state.hand:
            print("\nNo cards in hand! Drawing...")
            self.game.draw_card_for_current_player()
            return False
        
        card = self.get_card_choice()
        if not card:
            return False
        
        self.display_legal_moves(card)
        
        legal_positions = self.game.get_legal_placements(card)
        if not legal_positions:
            print("No legal moves available for this card!")
            input("Press Enter to continue...")
            return False
        
        position = self.get_position_choice()
        if not position:
            return False
        
        if self.game.play_turn(card, position):
            print(f"Card placed at ({position.row},{position.col})")
            return True
        else:
            print("Invalid move! Try again.")
            return False
    
    def play_ai_turn(self):
        print("\nAI is thinking...")
        time.sleep(1)
        
        if self.game_ai.play_ai_turn():
            print("AI made its move!")
            return True
        else:
            print("AI couldn't make a move!")
            return False
    
    def play_game(self):
        print("Welcome to Territory vs AI!")
        print("You are Player 1, AI is Player 2")
        print("Card types: T=Territory, F=Fortress, B=Bridge, C=Crown")
        print("Numbers show player control (1=You, 2=AI)")
        
        while not self.game.game_over:
            self.clear_screen()
            self.display_player_info()
            self.display_board()
            
            if self.game.current_player == Player.PLAYER1:
                self.display_hand()
                if self.play_human_turn():
                    input("Press Enter to continue...")
            else:
                if self.play_ai_turn():
                    input("Press Enter to continue...")
        
        self.clear_screen()
        self.display_player_info()
        self.display_board()
        print(f"\n=== GAME OVER ===")
        if self.game.winner == Player.PLAYER1:
            print("Congratulations! You won!")
        elif self.game.winner == Player.PLAYER2:
            print("AI wins! Better luck next time!")
        else:
            print("Game ended in a draw!")

def main():
    print("Choose AI difficulty:")
    print("1. Easy")
    print("2. Medium")
    print("3. Hard")
    
    while True:
        try:
            choice = input("Enter choice (1-3): ")
            if choice == "1":
                difficulty = "easy"
                break
            elif choice == "2":
                difficulty = "medium"
                break
            elif choice == "3":
                difficulty = "hard"
                break
            else:
                print("Invalid choice. Try again.")
        except:
            print("Invalid input. Try again.")
    
    ui = GameWithAIUI(difficulty)
    ui.play_game()

if __name__ == "__main__":
    main()