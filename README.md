# Sleng Interpreter
A custom scripting language interpreter with support for variables, arrays, functions, conditionals, loops, strings, and operators.

This interpreter allows you to run scripts written in the Sleng language. 
It supports standard operators, control flow statements, arrays, multi-dimensional arrays, string manipulation, and functions.

## Features
- Unary and binary operators (+, -, *, /, %, **, &, |, ^, <<, >>)
- Logical operators (and, or, not)
- Variables: let, const
- Arrays / Lists: 1D, 2D, 3ND, empty list support
- Functions with default parameters
- Conditional statements: if, elif, else
- Loops: while
- String operations with escape sequences (\n, \t, \r, \s, \\, \", \')
- Error reporting with line and column
- Built-in functions: echo, len, append, TypeName, addStr, eqStr, getIndexStr
- Comments using `#` for single-line comments

---

# Sleng Interpreter Rules

## Operator Precedence (Highest to Lowest)

|  Precedence | Operator               | Description                                      |            |
| ----------: | ---------------------- | ------------------------------------------------ | ---------- |
| 1 (Highest) | `()`                   | Parentheses (grouping)                           |            |
|           2 | `+x, -x, ~x, not`      | Unary plus, minus, bitwise NOT, logical NOT      |            |
|           3 | `**`                   | Exponentiation (right-to-left)                   |            |
|           4 | `*, /, //, %`          | Multiplication, division, floor division, modulo |            |
|           5 | `+, -`                 | Addition, subtraction                            |            |
|           6 | `<<, >>`               | Bitwise shift left/right                         |            |
|           7 | `&`                    | Bitwise AND                                      |            |
|           8 | `^`                    | Bitwise XOR                                      |            |
|           9 | `                      | `                                                | Bitwise OR |
|          10 | `==, !=, >, <, >=, <=` | Comparisons                                      |            |
|          11 | `and`                  | Logical AND                                      |            |
| 12 (Lowest) | `or`                   | Logical OR                                       |            |

---

## Data Types

* **Integers:** `0-9`
* **Strings:** Supports escape sequences `\\`, `\n`, `\t`, `\s`
* **Booleans:** `true`, `false`
* **array:** `items`

---

## Variables

### Declaration

```sleng
const, let name1, name2, ..., nameN = expr1, expr2, ..., exprN;
```

### Reassignment

```sleng
name1, name2, ..., nameN = expr1, expr2, ..., exprN;
```

### Usage

```sleng
a;
b;
c;
d;
```

---

## Arrays

### Declaration

```sleng
let arr = [item1, item2, ...];
```

### Nested Arrays

* 1D: `[expr1, expr2, ...]`
* 2D: `[[expr1, expr2], [expr3, expr4]]`
* 3D: `[[[expr1]], [[expr2]]]`
* Empty array: `[]`

### Array Item Rules

```sleng
((call) (const)) (const array->[])
```

### Reassignment

```sleng
arr[index1][index2]... = expr;
```

---

## Functions

### Definition

```sleng
fun name(var1, var2, ..., varN) {
    ins;
    ...
    return expr;
};
```

### Call

```sleng
name(expr1, expr2, ...);
name(expr1, expr2, ... )();
name(expr1, expr2, ...).n;
name(expr1, expr2, ...).n();
```

---

## Conditional Statements

```sleng
if (expr) {
    ins;
    ...
} elif (expr) {
    ins;
    ...
} else {
    ins;
    ...
};
```

---

## Loops

```sleng
while (expr) {
    ins;
    ...
    continue;
    break;
};
```

---

## Test Cases
app .sleng file me diye gaye test cases ko run karke interpreter ki functionality ko verify kar sakte hain. run karne ke liye, command line par `python main.py` ka use karein. us me aapko output milega jo har feature ko demonstrate karega.

# Example Usage
```php
# -------------------------------
# Unary and Binary Operator Tests
# -------------------------------
echo(+1, " -> Unary plus: value as it is\n");            # Unary plus, value unchanged
echo(-1, " -> Unary minus: negative value\n");           # Unary minus, negative
echo(~1, " -> Bitwise NOT: flips all bits\n");           # Bitwise NOT, flips bits
echo(not 1, " -> Logical NOT: True->False, False->True\n"); # Logical NOT
echo(1 ** 1, " -> Exponentiation: 1^1\n");              # Power operation
echo(1 * 1, " -> Multiplication\n");                    # Multiplication
echo(1 / 1, " -> Division\n");                          # Division
echo(1 // 1, " -> Floor division\n");                   # Floor division
echo(1 % 1, " -> Modulo\n");                            # Modulo
echo(1 + 1, " -> Addition\n");                          # Addition
echo(1 - 1, " -> Subtraction\n");                       # Subtraction
echo(1 >> 1, " -> Bitwise right shift\n");              # Right shift
echo(1 << 1, " -> Bitwise left shift\n");               # Left shift
echo(1 & 1, " -> Bitwise AND\n");                       # Bitwise AND
echo(1 ^ 1, " -> Bitwise XOR\n");                       # Bitwise XOR
echo(1 | 1, " -> Bitwise OR\n");                        # Bitwise OR
echo(1 == 1, " -> Equal comparison\n");                 # Equality check
echo(1 != 1, " -> Not equal comparison\n");             # Not equal
echo(1 > 1, " -> Greater than comparison\n");           # Greater than
echo(1 < 1, " -> Less than comparison\n");              # Less than
echo(1 <= 1, " -> Less than or equal comparison\n");    # Less than or equal
echo(1 >= 1, " -> Greater than or equal comparison\n"); # Greater than or equal
echo(1 and 1, " -> Logical AND\n");                     # Logical AND
echo(1 or 1, " -> Logical OR\n");                       # Logical OR

# -------------------------------
# Variable Assignment and Reassignment
# -------------------------------
let s = 0;             # Declare variable s
let m1 = 0;            # Declare variable m1

s = 12;                # Reassign s
m1 = 25;               # Reassign m1
echo(">>> Variable Reassignment Test <<<");
echo(s, " [s reassigned]");
echo(m1, " [m1 reassigned]");

# -------------------------------
# Multiple Variable Declaration
# -------------------------------
echo(">>> Multiple Declaration Test <<<");
let s1, m11 = 1, 25;   # Declare multiple variables, only m11 initialized
echo(s1, " [s1 uninitialized]"); 
echo(m11, " [m11 init]"); 

# -------------------------------
# Array / List Assignment
# -------------------------------
echo(">>> Array Assignment Test <<<");
s = [[15, 'samim'], 1 + 1, s];  # Nested array
echo(s, " [array assigned to s]");
echo(s[0], " [s[0]]");
echo(s[0][1], " [s[0][1]]");

# -------------------------------
# Function Definition and Call
# -------------------------------
echo(">>> Function Test <<<");
fun sum (var l = 0, var l1 = 1)    # Define function with default args
{
    return l + l1;                 # Return sum
};
echo(sum(12, 48), " [sum(12,48) call]"); # Call function

# -------------------------------
# Conditional Test
# -------------------------------
echo(">>> Conditional Test <<<");
s = 0;
if (s == 1)
{
    echo("1 eq [if branch]");      # If branch
}elif (s == 0){
    echo("0 eq [elif branch]");    # Elif branch
}else{
    echo("els [else branch]");     # Else branch
};

# -------------------------------
# While Loop Test 1
# -------------------------------
echo(">>> While Loop Test 1 <<<");
let i = 12;
while (1)                          # Infinite loop
{
    echo("break [while-1 enter]");
    break;                         # Break immediately
    echo("break11 [after break, unreachable]");
};

# -------------------------------
# While Loop Test 2
# -------------------------------
echo(">>> While Loop Test 2 <<<");
i = 2;
while (i)                          # Loop until i becomes 0/false
{
    i = i + 1;
    echo(i, " [while-2 increment + continue]");
    if (i == 4)
    {
        echo("loop break [i == 4]"); # Break when i==4
        break;
    };
    continue;                        # Continue to next iteration
    echo("continue11 [unreachable]");
};

# -------------------------------
# String Operations Test
# -------------------------------
echo(">>> String Operations Test <<<");
s = "\"samim " + "sk\"";            # Concatenate strings
echo(len(s), " -> len(s)\n");       # String length
echo(s, " -> s value\n");            # Print string
echo(addStr(s, "\\s(sa"), " -> addStr(s, \"\\s(sa\")\n"); # Add string
echo(eqStr(s, "s"), " -> eqStr(s, \"s\")\n");            # Compare strings
echo(TypeName(s), " -> TypeName(s)\n");                  # Type of s
echo(getIndexStr(s, 0), " -> getIndexStr(s, 0)\n");      # s get Index 0 

# -------------------------------
# List / Array Operations Test
# -------------------------------
echo(">>> List Operations Test <<<");
s = [];                              # Empty list
echo(s, " -> empty list\n");
append(s, 1);                        # Append element
echo(s, " -> after append(1)\n");
```

Ye code abhi Sleng Interpreter Python me hai. Aage ise C me convert kiya jayega, taaki:

Execution zyada fast ho.

Advanced features, jaise memory management, system-level operations, aur optimization, efficiently implement kiye ja saken.

Interpreter ka performance aur reliability dono improve ho.

Isse future me low-level enhancements aur complex features add karna asaan ho jayega.