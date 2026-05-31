import requests
from bs4 import BeautifulSoup

url = "https://www.bestblogs.dev/signin"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

response = requests.get(url, headers=headers)
print("状态码:", response.status_code)
print("\n页面内容前2000字符:\n")
print(response.text[:2000])

soup = BeautifulSoup(response.text, 'html.parser')
print("\n\n查找表单:")
forms = soup.find_all('form')
print(f"找到 {len(forms)} 个表单")

for i, form in enumerate(forms):
    print(f"\n表单 {i+1}:")
    print(f"  Action: {form.get('action')}")
    print(f"  Method: {form.get('method')}")
    inputs = form.find_all('input')
    print(f"  Input数量: {len(inputs)}")
    for inp in inputs:
        print(f"    - Name: {inp.get('name')}, Type: {inp.get('type')}, ID: {inp.get('id')}")

print("\n\n查找所有input元素:")
all_inputs = soup.find_all('input')
for inp in all_inputs:
    print(f"  Name: {inp.get('name')}, Type: {inp.get('type')}, ID: {inp.get('id')}, Class: {inp.get('class')}")

print("\n\n查找所有button元素:")
buttons = soup.find_all('button')
for btn in buttons:
    print(f"  Text: {btn.get_text(strip=True)}, Type: {btn.get('type')}, Class: {btn.get('class')}")
