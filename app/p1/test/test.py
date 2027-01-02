
from abc import ABC, abstractmethod
from typing import List, Optional
import asyncio

# Abstract base class
class Employee(ABC):

    def __init__(self, name: str, salary: float):
        self.name = name
        self.salary = salary

    @abstractmethod
    def calculate_bonus(self) -> float:
        pass

    @property
    def annual_salary(self) -> float:
        return self.salary * 12

if __name__ == "__main__":
    
    print("hamiiiidd ")
