"""
全局 API 测试脚本
测试所有主要 API 端点，确保数据正确返回
"""
import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000/api"

def get_token():
    """获取认证令牌"""
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    if response.status_code == 200:
        return response.json().get('token')
    else:
        print(f"✗ 登录失败: {response.text}")
        return None

def test_products_api(token):
    """测试产品 API"""
    print("\n" + "=" * 60)
    print("测试 1: 产品 API (GET /api/products)")
    print("=" * 60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/products?limit=10", headers=headers)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"响应结构: {list(data.keys())}")
        
        items = data.get('data', {}).get('items', [])
        total = data.get('data', {}).get('pagination', {}).get('total', 0)
        
        print(f"✓ 成功!")
        print(f"  - 总数: {total}")
        print(f"  - 返回数量: {len(items)}")
        
        if items:
            print(f"  - 示例商品: {items[0].get('name', 'N/A')}")
            return True
        else:
            print(f"  ✗ 警告: 没有返回商品数据")
            return False
    else:
        print(f"✗ 错误: {response.text}")
        return False

def test_warehouses_api(token):
    """测试仓库 API"""
    print("\n" + "=" * 60)
    print("测试 2: 仓库 API (GET /api/warehouses)")
    print("=" * 60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/warehouses?limit=10", headers=headers)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"响应结构: {list(data.keys())}")
        
        items = data.get('data', {}).get('items', [])
        
        print(f"✓ 成功!")
        print(f"  - 返回数量: {len(items)}")
        
        for wh in items[:3]:
            print(f"  - 仓库: {wh.get('name', 'N/A')} ({wh.get('warehouse_id', 'N/A')})")
        
        return True
    else:
        print(f"✗ 错误: {response.text}")
        return False

def test_trend_api(token):
    """测试销售趋势 API"""
    print("\n" + "=" * 60)
    print("测试 3: 销售趋势 API (GET /api/sales/trend)")
    print("=" * 60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/sales/trend?period=day", headers=headers)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"响应结构: {list(data.keys())}")
        
        trend_data = data.get('data', {})
        dates = trend_data.get('dates', [])
        sales = trend_data.get('sales', [])
        
        print(f"✓ 成功!")
        print(f"  - 数据点数: {len(dates)}")
        
        if dates:
            print(f"  - 日期范围: {dates[0]} 到 {dates[-1]}")
            print(f"  - 销量范围: {min(sales) if sales else 0} 到 {max(sales) if sales else 0}")
        
        return len(dates) > 0
    else:
        print(f"✗ 错误: {response.text}")
        return False

def test_inventory_logs_api(token):
    """测试库存日志 API"""
    print("\n" + "=" * 60)
    print("测试 4: 库存日志 API (GET /api/inventory/logs)")
    print("=" * 60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/inventory/logs?limit=10", headers=headers)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"响应结构: {list(data.keys())}")
        
        items = data.get('data', {}).get('items', [])
        
        print(f"✓ 成功!")
        print(f"  - 返回数量: {len(items)}")
        
        if items:
            print(f"  - 示例日志: {items[0].get('product_code', 'N/A')} - {items[0].get('log_type', 'N/A')}")
        
        return True
    else:
        print(f"✗ 错误: {response.text}")
        return False

def test_customers_api(token):
    """测试客户 API"""
    print("\n" + "=" * 60)
    print("测试 5: 客户 API (GET /api/customers)")
    print("=" * 60)
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/customers?limit=10", headers=headers)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"响应结构: {list(data.keys())}")
        
        items = data.get('data', {}).get('items', [])
        
        print(f"✓ 成功!")
        print(f"  - 返回数量: {len(items)}")
        
        return True
    else:
        print(f"✗ 错误: {response.text}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🍶 全局 API 测试脚本")
    print("=" * 60)
    print(f"\n开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    token = get_token()
    if not token:
        print("\n✗ 无法获取认证令牌，测试终止")
        exit(1)
    
    print("✓ 登录成功")
    
    results = []
    results.append(("产品 API", test_products_api(token)))
    results.append(("仓库 API", test_warehouses_api(token)))
    results.append(("销售趋势 API", test_trend_api(token)))
    results.append(("库存日志 API", test_inventory_logs_api(token)))
    results.append(("客户 API", test_customers_api(token)))
    
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    for name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, success in results if success)
    print(f"\n总计: {passed}/{len(results)} 测试通过")
    
    if passed == len(results):
        print("\n🎉 所有测试通过!")
    else:
        print("\n⚠️ 部分测试失败，请检查后端日志")
