// Logical operators. Use the symbols, the words, or a mix: both mean the same thing.
let int age = 20;
let bool hasTicket = true;

let bool canEnter = age >= 18 && hasTicket;
let bool alsoCanEnter = age >= 18 and hasTicket;
print("can enter: " + canEnter.str);
print("same result: " + (canEnter == alsoCanEnter).str);

let bool isChild = age < 13;
let bool isSenior = age >= 65;
print("discount: " + (isChild || isSenior).str);
print("discount: " + (isChild or isSenior).str);

// ! and not negate. They bind tighter than comparisons, so use parentheses.
print("not a child: " + (!isChild).str);
print("age is not over 30: " + (not (age > 30)).str);

// && and and bind tighter than || and or
print(true || false && false);

// The right side is skipped when the left side already decides the result
print(false && (1 / 0 == 0));
