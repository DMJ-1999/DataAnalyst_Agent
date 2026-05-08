"""测试表名自动修正功能"""
import re

def test_table_name_correction():
    """测试SQL表名自动修正"""

    test_cases = [
        ("SELECT * FROM sales", "SELECT * FROM sales_data"),
        ("SELECT * FROM Sales", "SELECT * FROM sales_data"),
        ("SELECT * FROM SALES", "SELECT * FROM sales_data"),
        ("SELECT * FROM sales WHERE date = '2024-01-01'", "SELECT * FROM sales_data WHERE date = '2024-01-01'"),
        ("SELECT * FROM sales_data", "SELECT * FROM sales_data"),
        ("SELECT s.* FROM sales s", "SELECT s.* FROM sales_data s"),
        ("SELECT * FROM sales JOIN products", "SELECT * FROM sales_data JOIN products"),
    ]

    print("=" * 60)
    print("Test Table Name Auto-Correction")
    print("=" * 60)

    passed = 0
    for i, (original, expected) in enumerate(test_cases, 1):
        # 应用修正
        corrected = re.sub(r'\bFROM\s+sales\b(?!_data)', 'FROM sales_data', original, flags=re.IGNORECASE)
        corrected = re.sub(r'\bJOIN\s+sales\b(?!_data)', 'JOIN sales_data', corrected, flags=re.IGNORECASE)

        status = "PASS" if corrected == expected else "FAIL"
        if corrected == expected:
            passed += 1

        print(f"\nTest {i}: {status}")
        print(f"Original:   {original}")
        print(f"Corrected:  {corrected}")
        print(f"Expected:   {expected}")

    print("\n" + "=" * 60)
    print(f"Result: {passed}/{len(test_cases)} tests passed")
    print("=" * 60)

if __name__ == "__main__":
    test_table_name_correction()
