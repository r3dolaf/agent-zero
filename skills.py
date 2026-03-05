import math
from typing import List, Dict

class AgentToolkit:
    def __init__(self):
        self.roman_numerals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}

    def is_palindrome(self, s: str) -> bool:
        return s == s[::-1]

    def calculate_factorial(self, n: int) -> int:
        return math.factorial(n)

    def generate_primes(self, limit: int) -> List[int]:
        def is_prime(num: int) -> bool:
            if num < 2:
                return False
            for i in range(2, int(num ** 0.5) + 1):
                if num % i == 0:
                    return False
            return True

        return [num for num in range(2, limit + 1) if is_prime(num)]

    def reverse_list(self, lst: List) -> List:
        return lst[::-1]

    def count_character_frequency(self, s: str) -> Dict[str, int]:
        frequency = {}
        for char in s:
            frequency[char] = frequency.get(char, 0) + 1
        return frequency

    def bubble_sort(self, lst: List) -> List:
        for i in range(len(lst)):
            for j in range(len(lst) - 1):
                if lst[j] > lst[j + 1]:
                    lst[j], lst[j + 1] = lst[j + 1], lst[j]
        return lst

    def find_longest_common_prefix(self, strs: List[str]) -> str:
        if not strs:
            return ""
        shortest_str = min(strs, key=len)
        for i, char in enumerate(shortest_str):
            for other in strs:
                if other[i] != char:
                    return shortest_str[:i]
        return shortest_str

    def merge_sorted_lists(self, list1: List, list2: List) -> List:
        result = []
        i, j = 0, 0
        while i < len(list1) and j < len(list2):
            if list1[i] < list2[j]:
                result.append(list1[i])
                i += 1
            else:
                result.append(list2[j])
                j += 1
        result.extend(list1[i:])
        result.extend(list2[j:])
        return result

    def roman_to_integer(self, s: str) -> int:
        result = 0
        for i in range(len(s)):
            if i > 0 and self.roman_numerals[s[i]] > self.roman_numerals[s[i - 1]]:
                result += self.roman_numerals[s[i]] - 2 * self.roman_numerals[s[i - 1]]
            else:
                result += self.roman_numerals[s[i]]
        return result

if __name__ == "__main__":
    agent_toolkit = AgentToolkit()
    print(agent_toolkit.calculate_factorial(5))  
    print(agent_toolkit.is_palindrome("radar"))  
    print(agent_toolkit.is_palindrome("python"))  
    print(agent_toolkit.generate_primes(10))  
    print(agent_toolkit.reverse_list([1, 2, 3, 4, 5]))  
    print(agent_toolkit.reverse_list(['a', 'b', 'c', 'd']))  
    print(agent_toolkit.count_character_frequency("hello")) 
    print(agent_toolkit.count_character_frequency("world"))
    
    # Removed Vector2D class as it's not related to the AgentToolkit
    # print(v1 + v2)
    # print(v1.dot_product(v2))
    
    numbers = [64, 34, 25, 12, 22, 11, 90]
    sorted_numbers = agent_toolkit.bubble_sort(numbers)
    print("Sorted numbers:", sorted_numbers)
    
    print(agent_toolkit.find_longest_common_prefix(["flower","flow","flight"])) 
    print(agent_toolkit.find_longest_common_prefix(["dog","racecar","car"])) 
    print(agent_toolkit.find_longest_common_prefix(["a","b","cd"]))
    
    print(agent_toolkit.merge_sorted_lists([1, 3, 5], [2, 4, 6]))  
    print(agent_toolkit.merge_sorted_lists([1, 2, 3], [4, 5, 6]))  
    print(agent_toolkit.merge_sorted_lists([], [1, 2, 3]))  
    print(agent_toolkit.merge_sorted_lists([1, 2, 3], []))
    print(agent_toolkit.roman_to_integer("XIV"))  
    print(agent_toolkit.roman_to_integer("MCMXC"))