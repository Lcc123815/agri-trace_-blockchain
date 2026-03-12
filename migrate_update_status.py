"""
更新商品状态字段以支持新的状态值
"""
import sqlite3

def migrate():
    conn = sqlite3.connect('traceability.db')
    cursor = conn.cursor()
    
    print("开始迁移数据库...")
    
    # 由于 SQLite 不支持直接修改 ENUM，我们需要重建表
    # 但为了简单起见，我们只更新现有数据的状态值
    
    # 更新 farmer_done 为 farmer_filled（如果还没有被下一环节扫描）
    cursor.execute("""
        UPDATE products_v2 
        SET current_status = 'farmer_filled' 
        WHERE current_status = 'farmer_done'
        AND NOT EXISTS (
            SELECT 1 FROM trace_stages 
            WHERE trace_stages.product_code = products_v2.product_code 
            AND trace_stages.stage_type = 'logistics'
        )
    """)
    
    print(f"更新了 {cursor.rowcount} 个农户状态")
    
    # 更新 logistics_done 为 logistics_filled
    cursor.execute("""
        UPDATE products_v2 
        SET current_status = 'logistics_filled' 
        WHERE current_status = 'logistics_done'
        AND NOT EXISTS (
            SELECT 1 FROM trace_stages 
            WHERE trace_stages.product_code = products_v2.product_code 
            AND trace_stages.stage_type = 'factory'
        )
    """)
    
    print(f"更新了 {cursor.rowcount} 个运输状态")
    
    # 更新 factory_done 为 factory_filled
    cursor.execute("""
        UPDATE products_v2 
        SET current_status = 'factory_filled' 
        WHERE current_status = 'factory_done'
        AND NOT EXISTS (
            SELECT 1 FROM trace_stages 
            WHERE trace_stages.product_code = products_v2.product_code 
            AND trace_stages.stage_type = 'store'
        )
    """)
    
    print(f"更新了 {cursor.rowcount} 个工厂状态")
    
    conn.commit()
    conn.close()
    
    print("迁移完成！")

if __name__ == "__main__":
    migrate()
