// Arithmetic: precedence, parentheses, left-to-right evaluation, unary minus
let int a = 10;
let int b = 3;

print("a + b * 2 = " + (a + b * 2).str);
print("(a + b) * 2 = " + ((a + b) * 2).str);
print("a - b - 2 = " + (a - b - 2).str);
print("a / b = " + (a / b).str);
print("a % b = " + (a % b).str);
print("-a + b = " + (-a + b).str);

// int and num never mix without an explicit conversion
let num ratio = a.num / b.num;
print("ratio = " + ratio.str);
