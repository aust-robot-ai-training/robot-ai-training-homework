text=input("Input:")
vowels=['a','e','u','i','o','A','E','I','O','U']
result=""
for char in text:
    if char not in vowels:
        result=result+char
print("Output:",result)