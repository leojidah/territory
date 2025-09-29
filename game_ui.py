from territory_game import *
import os

class GameUI:
    def __init__(self):
        self.game = TerritoryGame()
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
        print(f"\n=== TERRITORY GAME ===")
        print(f"Current Player: Player {self.game.current_player.value}")
        
        for player, state in self.game.player_states.items():
            print(f"\nPlayer {player.value}:")
            print(f"  Territory Count: {len(state.controlled_territories)}")
            print(f"  Score: {state.score}")
            print(f"  Cards in Hand: {len(state.hand)}")
            print(f"  Cards in Deck: {self.game.decks[player].cards_remaining()}")
    
    def display_hand(self):
        current_state = self.game.get_current_player_state()
        print(f"\nPlayer {self.game.current_player.value}'s Hand:")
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
    
    def play_game(self):
        print("Welcome to Territory!")
        print("Card types: T=Territory, F=Fortress, B=Bridge, C=Crown")
        print("Numbers show player control (1 or 2)")
        
        while not self.game.game_over:
            self.clear_screen()
            self.display_player_info()
            self.display_board()
            self.display_hand()
            
            current_state = self.game.get_current_player_state()
            if not current_state.hand:
                print("\nNo cards in hand! Drawing...")
                self.game.draw_card_for_current_player()
                continue
            
            card = self.get_card_choice()
            if not card:
                continue
            
            self.display_legal_moves(card)
            
            legal_positions = self.game.get_legal_placements(card)
            if not legal_positions:
                print("No legal moves available for this card!")
                input("Press Enter to continue...")
                continue
            
            position = self.get_position_choice()
            if not position:
                continue
            
            if self.game.play_turn(card, position):
                print(f"Card placed at ({position.row},{position.col})")
            else:
                print("Invalid move! Try again.")
            
            input("Press Enter to continue...")
        
        self.clear_screen()
        self.display_player_info()
        self.display_board()
        print(f"\n=== GAME OVER ===")
        if self.game.winner:
            print(f"Winner: Player {self.game.winner.value}!")
        else:
            print("Game ended in a draw!")

if __name__ == "__main__":
    ui = GameUI()
    ui.play_game()