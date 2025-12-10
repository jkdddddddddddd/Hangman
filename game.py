import turtle
import random
import string
import winsound
from words import words  # Make sure you have words.py in the same folder!

# --- 1. GAME SETUP ---
turtle.setup(2000, 1000)
wn = turtle.Screen()
wn.title("Hangman!")
wn.bgpic("paper.gif")


# 4 Turtles
# 1: man
man = turtle.Turtle()
man.pensize(5)
man.speed(0)
man.hideturtle()

# 2: word_turtle
word_turtle = turtle.Turtle()
word_turtle.penup()
word_turtle.hideturtle()
word_turtle.goto(-200, -200)

# 3: wrong_turtle
wrong_turtle = turtle.Turtle()
wrong_turtle.penup()
wrong_turtle.hideturtle()
wrong_turtle.goto(-200, -300)

# 4: score_turtle
score_turtle = turtle.Turtle()
score_turtle.penup()
score_turtle.hideturtle()
score_turtle.goto(-950, 420)

# --- 2. GAME STATE & LEADERBOARD VARIABLES ---
chosen_word = ""
guessed_letters = set()
wrong_letters = set()
max_wrong_guesses = 6

# Leaderboard variables
current_streak = 0
high_score = 0
LEADERBOARD_FILE = "hangman_highscore.txt"

def get_random_word(word_list):
    """Gets a single, valid random word from the list."""
    word = random.choice(word_list)
    while '-' in word or ' ' in word:
        word = random.choice(word_list)
    return word.upper()

# --- 3. LEADERBOARD FUNCTIONS ---

def load_high_score():
    """Tries to load the high score from a file."""
    global high_score
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            high_score = int(f.read())
    except (FileNotFoundError, ValueError):
        high_score = 0

def save_high_score():
    """Saves the current high score to a file."""
    try:
        with open(LEADERBOARD_FILE, "w") as f:
            f.write(str(high_score))
    except Exception as e:
        print(f"Error saving high score: {e}")

def update_score_display():
    """Clears and redraws the streak and high score."""
    score_turtle.clear()
    score_turtle.write(
        f"Current Streak: {current_streak}\nHigh Score: {high_score}",
        align="left", 
        font=("Comic Sans MS", 20, "bold")
    )

# --- 4. HANGMAN DRAWING FUNCTIONS ---

def draw_gallows():
    man.setheading(0)
    man.penup()
    man.goto(-150, -100)
    man.pendown()
    man.forward(300) # Base
    man.backward(150)
    man.left(90)
    man.forward(350) # Post
    man.right(90)
    man.forward(150) # Beam
    man.right(90)
    man.forward(50)  # Rope

def draw_head():
    man.right(90)
    man.circle(25, 360)
    man.left(90)

def draw_body():
    man.penup()
    man.forward(50)
    man.pendown()
    man.forward(75)

def draw_left_arm():
    man.backward(75)
    man.left(45)
    man.forward(50)
    man.backward(50)
    man.right(45)
    man.forward(75)

def draw_right_arm():
    man.backward(75)
    man.right(45)
    man.forward(50)
    man.backward(50)
    man.left(45)
    man.forward(75)

def draw_left_leg():
    man.left(30)
    man.forward(70)
    man.backward(70)
    man.right(30)

def draw_right_leg():
    man.right(30)
    man.forward(70)
    man.backward(70)
    man.left(30)

# List of functions to call for each wrong guess
hangman_parts = [
    draw_head, draw_body, draw_left_arm, 
    draw_right_arm, draw_left_leg, draw_right_leg
]

# --- 5. GAME DISPLAY FUNCTIONS ---

def update_word_display():
    """Clears and redraws the _ _ _ display with correct letters."""
    word_turtle.clear()
    display_string = ""
    for letter in chosen_word:
        if letter in guessed_letters:
            display_string += letter + " "
        else:
            display_string += "_ "
    
    word_turtle.write(display_string, align="left", font=("Comic Sans MS", 40, "bold"))

def update_wrong_letters():
    """Clears and redraws the list of wrong letters."""
    wrong_turtle.clear()
    display_string = "Wrong guesses: " + " ".join(sorted(list(wrong_letters)))
    wrong_turtle.write(display_string, align="left", font=("Comic Sans MS", 20, "normal"))

def show_game_over(message):
    """Displays win/loss message and 'Play Again' prompt."""
    
    # Stop listening for letter keys
    for letter_char in string.ascii_lowercase:
        wn.onkeypress(None, letter_char)
    
    word_turtle.goto(0, 0)
    word_turtle.color("red" if "lost" in message else "green")
    word_turtle.write(message, align="center", font=("Comic Sans MS", 50, "bold"))
    
    # Add 'Play Again' prompt
    word_turtle.goto(0, -60)
    word_turtle.color("black") # Reset color
    word_turtle.write("Press 'Enter' to play again", align="center", font=("Comic Sans MS", 30, "normal"))
    
    # Listen for the "Enter" key (called "Return") to restart
    wn.onkeypress(start_game, "Return")
    wn.listen()


# --- 6. CORE GAME LOGIC & KEY HANDLER ---

def handle_guess(letter):
    """This is the main function that runs every time a key is pressed."""
    global current_streak, high_score
    
    # Ignore keys that aren't letters or have already been guessed
    if letter not in string.ascii_uppercase or \
       letter in guessed_letters or \
       letter in wrong_letters:
        return

    # Check if the letter is in the word
    if letter in chosen_word:
        # Adds the letter to the word
        guessed_letters.add(letter)
        # Plays correct guess sound effect
        winsound.PlaySound("correct_sound_effect.wav",winsound.SND_ASYNC | winsound.SND_FILENAME)
    else:
        wrong_letters.add(letter)
        # Play wrong guess sound effect
        winsound.PlaySound("wrong_sound_effect.wav",winsound.SND_ASYNC | winsound.SND_FILENAME)
        # Draw next hangman part
        hangman_parts[len(wrong_letters) - 1]()
        # Update the wrong letters display
        update_wrong_letters()

    # Update the word display (blanks)
    update_word_display()
    
    # --- Check for Win or Loss ---
    # Win condition
    if all(char in guessed_letters for char in chosen_word):
        # Play sound effect
        winsound.PlaySound("cheer.wav", winsound.SND_ASYNC | winsound.SND_FILENAME)
        # Update streak
        current_streak += 1
        if current_streak > high_score:
            high_score = current_streak
            save_high_score() # Save the new high score
        update_score_display() # Show the new streak
        show_game_over("You won!")
        
    # Loss condition
    elif len(wrong_letters) >= max_wrong_guesses:
        # Play sound effect
        winsound.PlaySound("booing.wav", winsound.SND_ASYNC)
        # Reset streak
        current_streak = 0
        update_score_display() # Show the reset streak
        show_game_over(f"You lost! The word was: {chosen_word}")

# --- 7. START/RESTART FUNCTION ---

def start_game():
    """Initializes all variables and drawings for a new game."""
    global chosen_word, guessed_letters, wrong_letters

    # Disable the 'Enter' key listener during the game
    wn.onkeypress(None, "Return")

    # Reset game state variables
    chosen_word = get_random_word(words)
    guessed_letters = set()
    wrong_letters = set()
    
    # Reset all turtle drawings
    man.clear()
    word_turtle.clear()
    wrong_turtle.clear()
    
    # Reset turtle positions
    word_turtle.goto(-200, -200)
    word_turtle.color("black")
    wrong_turtle.goto(-200, -300)

    # Draw the starting interface
    draw_gallows()
    update_word_display()
    update_wrong_letters()
    update_score_display()

    # Re-enable all letter key listeners
    for letter_char in string.ascii_lowercase:
        wn.onkeypress(lambda l=letter_char: handle_guess(l.upper()), letter_char)

    wn.listen() # Make sure the screen is listening for letter keys

# --- 8. START THE GAME ---

load_high_score() # Load the high score once at the very beginning
start_game()
wn.mainloop()