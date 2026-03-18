import tkinter as tk
from tkinter import messagebox
import math
import random
import ast
import operator

# ===========================
# Safe evaluation functions
# ===========================
# Allowed operators
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg
}

def safe_eval(expr, ans_value=0):
    """
    Safely evaluate math expressions using AST.
    Supports +, -, *, /, %, **, unary -.
    Replaces 'Ans' with ans_value.
    """
    expr = expr.replace("Ans", str(ans_value))
    try:
        tree = ast.parse(expr, mode='eval')
        return _eval_ast(tree.body)
    except ZeroDivisionError:
        raise ZeroDivisionError
    except Exception:
        raise ValueError("Invalid input!")

def _eval_ast(node):
    if isinstance(node, ast.BinOp):
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        op_type = type(node.op)
        if op_type in OPS:
            return OPS[op_type](left, right)
        else:
            raise ValueError("Unsupported operator")
    elif isinstance(node, ast.UnaryOp):
        operand = _eval_ast(node.operand)
        op_type = type(node.op)
        if op_type in OPS:
            return OPS[op_type](operand)
        else:
            raise ValueError("Unsupported unary operator")
    elif isinstance(node, ast.Num):
        return node.n
    else:
        raise ValueError("Unsupported expression")

# ===========================
# Setup main window
# ===========================
root = tk.Tk()
root.title("🔥 Ultra Python Calculator & Mini Game 🔥")
root.geometry("450x600")
root.resizable(False, False)

# ===========================
# Global variables
# ===========================
history = []
last_result = 0
game_score = 0
game_questions = 5

# ===========================
# Display
# ===========================
display_var = tk.StringVar()
display_var.set("0")

display = tk.Label(root, textvariable=display_var, font=("Arial", 24), bg="white", anchor='e', relief="sunken", bd=3)
display.pack(fill='both', ipadx=8, pady=10)

# ===========================
# Functions
# ===========================
def press(num):
    current = display_var.get()
    # Avoid multiple leading zeros
    if current == "0" and num != '.':
        display_var.set(str(num))
    else:
        # Avoid multiple dots
        if num == '.' and '.' in current.split()[-1]:
            return
        display_var.set(current + str(num))

def clear_display():
    display_var.set("0")

def calculate():
    global last_result
    expr = display_var.get()
    try:
        result = safe_eval(expr, last_result)
        display_var.set(result)
        last_result = result
        history.append(f"{expr} = {result}")
    except ZeroDivisionError:
        display_var.set("Error")
        messagebox.showerror("Error", "Division by zero!")
    except Exception as e:
        display_var.set("Error")
        messagebox.showerror("Error", str(e))

def show_history():
    if history:
        messagebox.showinfo("History", "\n".join(history))
    else:
        messagebox.showinfo("History", "No calculations yet.")

def sqrt_operation():
    global last_result
    expr = display_var.get()
    try:
        value = safe_eval(expr, last_result)
        if value < 0:
            raise ValueError("Cannot take sqrt of negative number!")
        result = math.sqrt(value)
        display_var.set(result)
        last_result = result
        history.append(f"sqrt({value}) = {result}")
    except Exception as e:
        display_var.set("Error")
        messagebox.showerror("Error", str(e))

def percent_operation():
    global last_result
    expr = display_var.get()
    try:
        value = safe_eval(expr, last_result)
        result = value / 100
        display_var.set(result)
        last_result = result
        history.append(f"({expr})% = {result}")
    except Exception as e:
        display_var.set("Error")
        messagebox.showerror("Error", str(e))

# ===========================
# Mini Game
# ===========================
def start_game():
    global game_score
    game_score = 0
    ask_question(1)

def ask_question(q_number):
    if q_number > game_questions:
        messagebox.showinfo("Mini Game", f"Game Over! Your score: {game_score}/{game_questions}")
        return

    a = random.randint(1, 20)
    b = random.randint(1, 20)
    op = random.choice(["+", "-", "*"])
    answer = safe_eval(f"{a}{op}{b}")

    def check_answer(user_input):
        global game_score
        try:
            if int(user_input) == answer:
                messagebox.showinfo("Result", "Correct!")
                game_score += 1
            else:
                messagebox.showinfo("Result", f"Wrong! The answer was {answer}")
        except:
            messagebox.showerror("Result", f"Invalid input! The answer was {answer}")
        game_entry.delete(0, tk.END)
        game_window.destroy()
        ask_question(q_number + 1)

    game_window = tk.Toplevel(root)
    game_window.title(f"Question {q_number}")
    tk.Label(game_window, text=f"{a} {op} {b} = ?", font=("Arial", 18)).pack(pady=10)
    game_entry = tk.Entry(game_window, font=("Arial", 18))
    game_entry.pack(pady=10)
    tk.Button(game_window, text="Submit", font=("Arial", 14), command=lambda: check_answer(game_entry.get())).pack(pady=10)
    game_entry.focus()

# ===========================
# Buttons
# ===========================
button_frame = tk.Frame(root)
button_frame.pack()

buttons = [
    ['7','8','9','/'],
    ['4','5','6','*'],
    ['1','2','3','-'],
    ['0','.','+','**'],
    ['C','sqrt','%','Ans'],
    ['=','History','Game','Quit']
]

colors = {
    'number': '#d3d3d3',        # light gray
    'operation': '#ff9900',     # orange
    'special': '#3399ff',       # blue
    '=': '#33cc33',             # green
    'control': '#9933ff'        # purple
}

for r, row in enumerate(buttons):
    for c, btn in enumerate(row):
        def cmd(x=btn):
            global last_result
            if x == "C":
                clear_display()
            elif x == "=":
                calculate()
            elif x == "History":
                show_history()
            elif x == "sqrt":
                sqrt_operation()
            elif x == "%":
                percent_operation()
            elif x == "Game":
                start_game()
            elif x == "Quit":
                root.quit()
            elif x == "Ans":
                display_var.set(display_var.get() + str(last_result))
            else:
                press(x)

        if btn.isdigit() or btn == '.':
            bg = colors['number']
        elif btn in ['+','-','*','/','%','**']:
            bg = colors['operation']
        elif btn in ['C','sqrt','Ans']:
            bg = colors['special']
        elif btn == '=':
            bg = colors['=']
        else:
            bg = colors['control']

        tk.Button(button_frame, text=btn, width=10, height=3, bg=bg, command=cmd).grid(row=r, column=c)

# ===========================
# Run the app
# ===========================
root.mainloop()
