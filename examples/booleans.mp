// Booleans and comparisons
let int age = 20;
let bool adult = age >= 18;
let bool underage = age < 18;

print("age: " + age.str);
print("adult: " + adult.str);
print("underage: " + underage.str);

// Equality works on any two values of the same type
print("same name: " + ("Mapple" == "Mapple").str);
print("same flag: " + (adult == underage).str);

// A bool prints as true or false
print(adult);

// Text can be turned into a bool, but only "true" or "false" is accepted
let bool answer = "true".bool;
print(answer);
