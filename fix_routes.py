"""
Script để cập nhật tất cả routes cũ sang mới trong templates
"""
import os
import re

# Mapping routes cũ sang mới
ROUTE_MAPPING = {
    "main.dashboard": "dashboard.index",
    "main.accounts": "tai_khoan.index",
    "main.add_account": "tai_khoan.create",
    "main.edit_account": "tai_khoan.edit",
    "main.delete_account": "tai_khoan.delete",
    "main.transfer_money": "tai_khoan.transfer",
    "main.transactions": "giao_dich.index",
    "main.add_transaction": "giao_dich.create",
    "main.edit_transaction": "giao_dich.edit",
    "main.delete_transaction": "giao_dich.delete",
    "main.loans": "khoan_no.index",
    "main.add_loan": "khoan_no.create",
    "main.edit_loan": "khoan_no.edit",
    "main.delete_loan": "khoan_no.delete",
    "main.reports": "reports.index_reports",
}

def fix_routes_in_file(filepath):
    """Sửa routes trong một file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Thay thế tất cả routes
    for old_route, new_route in ROUTE_MAPPING.items():
        # Tìm url_for('old_route')
        pattern = rf"url_for\(['\"]({re.escape(old_route)})['\"]"
        replacement = f"url_for('{new_route}'"
        content = re.sub(pattern, replacement, content)
    
    # Chỉ ghi nếu có thay đổi
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    """Main function"""
    templates_dir = 'templates'
    fixed_count = 0
    
    print("🔧 Đang cập nhật routes trong templates...")
    
    for filename in os.listdir(templates_dir):
        if filename.endswith('.html'):
            filepath = os.path.join(templates_dir, filename)
            if fix_routes_in_file(filepath):
                print(f"✅ Fixed: {filename}")
                fixed_count += 1
            else:
                print(f"⏭️  Skipped: {filename} (không cần fix)")
    
    print(f"\n🎉 Đã cập nhật {fixed_count} files!")

if __name__ == '__main__':
    main()
