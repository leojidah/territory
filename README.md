# Territory - Turn-Based Tactical Deckbuilding Game

A strategic card game where two players compete to control territory on a 7x7 grid through tactical card placement.

## Game Overview

Territory is a turn-based game where players use different types of cards to expand their control over a game board. The goal is to control the majority of the board or achieve a high score through strategic card placement.

### Card Types

- **Territory (T)**: Basic land tiles that expand your control
- **Fortress (F)**: Defensive tiles that block opponent expansion  
- **Bridge (B)**: Connects separated territories, enabling strategic jumps
- **Crown (C)**: Multiplier cards that increase points from connected territories

### Game Rules

1. **Setup**: Each player starts with 3 cards and controls 2 starting positions
2. **Turn Flow**: 
   - Draw a card (if hand has less than 3 cards)
   - Play one card following placement rules
   - Calculate territory control and scores
3. **Placement Rules**:
   - Cards must be placed adjacent to existing controlled territory
   - Crowns can only be placed on already controlled territory
   - Fortresses block opponent expansion
   - Bridges allow influence across gaps

### Win Conditions

- Control more than 25 spaces (majority of the 49-space board)
- Achieve a scoring target using Crown multipliers
- Block opponent from making legal moves

## Files

- `territory_game.py` - Core game logic and data structures
- `game_ui.py` - Human vs Human console interface
- `ai_player.py` - AI opponent with configurable difficulty
- `game_with_ai_ui.py` - Human vs AI console interface
- `test_game.py` - Unit tests and game simulation

## How to Run

### Human vs Human
```bash
python game_ui.py
```

### Human vs AI
```bash
python game_with_ai_ui.py
```

### Run Tests
```bash
python test_game.py
```

## Game Interface

The console displays:
- 7x7 grid with player positions marked as 1 (you) or 2 (opponent/AI)
- Card placements shown as `[T1]`, `[F2]`, etc.
- Your current hand and legal moves
- Territory count and scores for both players

## AI Difficulty Levels

- **Easy**: Makes random strategic decisions with some randomness
- **Medium**: Balanced offensive and defensive play
- **Hard**: Advanced strategic evaluation with enhanced decision making

## Game Strategy Tips

1. **Early Game**: Focus on expanding territory and controlling key positions
2. **Mid Game**: Use Fortresses to block opponent expansion strategically  
3. **Late Game**: Place Crowns to maximize scoring from large connected territories
4. **Bridges**: Use to connect separated territory clusters for tactical advantages

Enjoy playing Territory!