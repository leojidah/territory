from enum import Enum
from typing import List, Optional, Tuple, Set
from dataclasses import dataclass
import random

class CardType(Enum):
    TERRITORY = "territory"
    FORTRESS = "fortress"
    BRIDGE = "bridge"
    CROWN = "crown"

class Player(Enum):
    PLAYER1 = 1
    PLAYER2 = 2

@dataclass
class Position:
    row: int
    col: int
    
    def __hash__(self):
        return hash((self.row, self.col))
    
    def __eq__(self, other):
        return self.row == other.row and self.col == other.col

@dataclass
class Card:
    card_type: CardType
    player: Player
    
    def __str__(self):
        return f"{self.card_type.value}({self.player.value})"

@dataclass
class BoardTile:
    position: Position
    card: Optional[Card] = None
    controlled_by: Optional[Player] = None
    
    def is_empty(self) -> bool:
        return self.card is None
    
    def is_controlled_by(self, player: Player) -> bool:
        return self.controlled_by == player

class GameBoard:
    def __init__(self, size: int = 7):
        self.size = size
        self.tiles = {}
        self._initialize_board()
    
    def _initialize_board(self):
        for row in range(self.size):
            for col in range(self.size):
                pos = Position(row, col)
                self.tiles[pos] = BoardTile(pos)
    
    def get_tile(self, position: Position) -> Optional[BoardTile]:
        return self.tiles.get(position)
    
    def is_valid_position(self, position: Position) -> bool:
        return 0 <= position.row < self.size and 0 <= position.col < self.size
    
    def get_adjacent_positions(self, position: Position) -> List[Position]:
        adjacent = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_pos = Position(position.row + dr, position.col + dc)
                if self.is_valid_position(new_pos):
                    adjacent.append(new_pos)
        return adjacent
    
    def place_card(self, position: Position, card: Card) -> bool:
        if not self.is_valid_position(position):
            return False
        
        tile = self.get_tile(position)
        if tile and tile.is_empty():
            tile.card = card
            tile.controlled_by = card.player
            return True
        return False

class PlayerState:
    def __init__(self, player: Player):
        self.player = player
        self.hand: List[Card] = []
        self.controlled_territories: Set[Position] = set()
        self.score = 0
        self.starting_positions: List[Position] = []
    
    def add_card_to_hand(self, card: Card):
        if len(self.hand) < 3:
            self.hand.append(card)
    
    def remove_card_from_hand(self, card: Card) -> bool:
        if card in self.hand:
            self.hand.remove(card)
            return True
        return False
    
    def has_cards(self) -> bool:
        return len(self.hand) > 0

class Deck:
    def __init__(self, player: Player):
        self.player = player
        self.cards = []
        self._initialize_deck()
    
    def _initialize_deck(self):
        self.cards.extend([Card(CardType.TERRITORY, self.player) for _ in range(15)])
        self.cards.extend([Card(CardType.FORTRESS, self.player) for _ in range(8)])
        self.cards.extend([Card(CardType.BRIDGE, self.player) for _ in range(6)])
        self.cards.extend([Card(CardType.CROWN, self.player) for _ in range(4)])
        random.shuffle(self.cards)
    
    def draw_card(self) -> Optional[Card]:
        if self.cards:
            return self.cards.pop()
        return None
    
    def cards_remaining(self) -> int:
        return len(self.cards)

class TerritoryGame:
    def __init__(self):
        self.board = GameBoard()
        self.current_player = Player.PLAYER1
        self.player_states = {
            Player.PLAYER1: PlayerState(Player.PLAYER1),
            Player.PLAYER2: PlayerState(Player.PLAYER2)
        }
        self.decks = {
            Player.PLAYER1: Deck(Player.PLAYER1),
            Player.PLAYER2: Deck(Player.PLAYER2)
        }
        self.game_over = False
        self.winner = None
        self._setup_starting_positions()
        self._deal_initial_hands()
    
    def _setup_starting_positions(self):
        self.player_states[Player.PLAYER1].starting_positions = [Position(0, 3), Position(3, 0)]
        self.player_states[Player.PLAYER2].starting_positions = [Position(6, 3), Position(3, 6)]
        
        for player, state in self.player_states.items():
            for pos in state.starting_positions:
                state.controlled_territories.add(pos)
                tile = self.board.get_tile(pos)
                if tile:
                    tile.controlled_by = player
    
    def _deal_initial_hands(self):
        for player, deck in self.decks.items():
            for _ in range(3):
                card = deck.draw_card()
                if card:
                    self.player_states[player].add_card_to_hand(card)
    
    def get_current_player_state(self) -> PlayerState:
        return self.player_states[self.current_player]
    
    def switch_turn(self):
        self.current_player = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1
    
    def is_valid_placement(self, position: Position, card: Card) -> bool:
        if not self.board.is_valid_position(position):
            return False
        
        tile = self.board.get_tile(position)
        if not tile or not tile.is_empty():
            return False
        
        player_state = self.player_states[card.player]
        
        if card.card_type == CardType.CROWN:
            return position in player_state.controlled_territories
        
        adjacent_positions = self.board.get_adjacent_positions(position)
        for adj_pos in adjacent_positions:
            if adj_pos in player_state.controlled_territories:
                return True
        
        return False
    
    def place_card(self, position: Position, card: Card) -> bool:
        if not self.is_valid_placement(position, card):
            return False
        
        if not self.board.place_card(position, card):
            return False
        
        player_state = self.player_states[card.player]
        if not player_state.remove_card_from_hand(card):
            return False
        
        self._update_territory_control(position, card)
        self._calculate_scores()
        return True
    
    def _update_territory_control(self, position: Position, card: Card):
        player_state = self.player_states[card.player]
        
        if card.card_type in [CardType.TERRITORY, CardType.FORTRESS]:
            player_state.controlled_territories.add(position)
        elif card.card_type == CardType.BRIDGE:
            player_state.controlled_territories.add(position)
            self._apply_bridge_effect(position, card.player)
    
    def _apply_bridge_effect(self, bridge_position: Position, player: Player):
        player_state = self.player_states[player]
        adjacent_positions = self.board.get_adjacent_positions(bridge_position)
        
        for adj_pos in adjacent_positions:
            tile = self.board.get_tile(adj_pos)
            if tile and tile.is_empty():
                connected_territories = self._get_connected_territories(adj_pos, player)
                if connected_territories:
                    player_state.controlled_territories.add(adj_pos)
                    tile.controlled_by = player
    
    def _get_connected_territories(self, position: Position, player: Player) -> Set[Position]:
        visited = set()
        to_visit = [position]
        connected = set()
        
        while to_visit:
            current = to_visit.pop()
            if current in visited:
                continue
            visited.add(current)
            
            tile = self.board.get_tile(current)
            if tile and tile.is_controlled_by(player):
                connected.add(current)
                adjacent = self.board.get_adjacent_positions(current)
                for adj in adjacent:
                    if adj not in visited:
                        to_visit.append(adj)
        
        return connected
    
    def _calculate_scores(self):
        for player, state in self.player_states.items():
            base_score = len(state.controlled_territories)
            crown_multiplier = self._get_crown_multiplier(player)
            state.score = base_score * crown_multiplier
    
    def _get_crown_multiplier(self, player: Player) -> int:
        multiplier = 1
        player_state = self.player_states[player]
        
        for pos in player_state.controlled_territories:
            tile = self.board.get_tile(pos)
            if tile and tile.card and tile.card.card_type == CardType.CROWN:
                connected_territories = self._get_connected_territories(pos, player)
                multiplier += len(connected_territories)
        
        return multiplier
    
    def draw_card_for_current_player(self):
        player_state = self.get_current_player_state()
        if len(player_state.hand) < 3:
            deck = self.decks[self.current_player]
            card = deck.draw_card()
            if card:
                player_state.add_card_to_hand(card)
    
    def get_legal_placements(self, card: Card) -> List[Position]:
        legal_positions = []
        for row in range(self.board.size):
            for col in range(self.board.size):
                pos = Position(row, col)
                if self.is_valid_placement(pos, card):
                    legal_positions.append(pos)
        return legal_positions
    
    def check_win_conditions(self):
        for player, state in self.player_states.items():
            if len(state.controlled_territories) > 24:
                self.game_over = True
                self.winner = player
                return
            
            if state.score >= 50:
                self.game_over = True
                self.winner = player
                return
        
        opponent = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1
        opponent_state = self.player_states[opponent]
        
        if not opponent_state.has_cards() and self.decks[opponent].cards_remaining() == 0:
            has_legal_moves = False
            for card in opponent_state.hand:
                if self.get_legal_placements(card):
                    has_legal_moves = True
                    break
            
            if not has_legal_moves:
                self.game_over = True
                self.winner = self.current_player
    
    def play_turn(self, card: Card, position: Position) -> bool:
        if self.game_over:
            return False
        
        current_state = self.get_current_player_state()
        if card not in current_state.hand:
            return False
        
        if not self.place_card(position, card):
            return False
        
        self.check_win_conditions()
        
        if not self.game_over:
            self.draw_card_for_current_player()
            self.switch_turn()
        
        return True