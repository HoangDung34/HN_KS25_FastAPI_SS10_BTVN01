'''
1. Chỉ ra lỗi bằng test case cụ thể
    1.1. Test case
        Hành vi lỗi: Thiếu lệnh xác thực lưu dữ liệu
        Hậu quả đối với Database MySQL: Dữ liệu chỉ được thêm vào Session, không được ghi vào bảng API vẫn trả về thành công nhưng khi kiểm tra MySQL lại không có 
        bản ghi nào
        cách khắc phục bằng SQLAIchemy: Sau db.add(new_product) gọi db.commit() để xác nhận transaction và lưu dữ liệu vào database

    1.2. Test Case
        Hành vi lỗi: Không giải phóng/đóng Session
        Hậu quả đối với Database MySQL: nếu nhiều request sẽ làm connection pool bị quá tải gây mất kết nối và giảm hiệu năng hệ thống
        cách khắc phục bằng SQLAIchemy: gọi db.close() đặt trong khối finally để đảm bảo Session luôn được đóng kể cả khi xảy ra lỗi.
'''
# 2. SỬA CODE
from fastapi import FastAPI, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float

app = FastAPI()

@app.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate):
    db = SessionLocal()
    try:
        new_product = ProductModel(sku=product.sku, name=product.name, price=product.price)

        db.add(new_product)
        db.commit()              
        db.refresh(new_product)  

        return {
            "message": "Product created successfully",
            "data": {
                "id": new_product.id,
                "sku": new_product.sku,
                "name": new_product.name,
                "price": new_product.price
            }
        }
    finally:
        db.close()               