from fastapi import Depends,FastAPI
from starlette.middleware.cors import CORSMiddleware
from models import Product
from database import engine, session
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

database_models.Base.metadata.create_all(bind=engine)

# products = [
#     Product(id=1, name="phone", description="budget name", price=99, quantity=10),
#     Product(id=2, name="Iphone", description="17 Prom MAX", price=99000, quantity=10),  
#     Product(id=3, name="Samsung Ultra", description="Sony pixel camera", price=120000, quantity=10),  
#     Product(id=4, name="Mac Book", description="Comfortable working for corporate", price=99000, quantity=10),  
#     Product(id=5, name="Chrome Book", description="Laptop", price=19000, quantity=10),  
# ]

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = session()
    count = db.query(database_models.Product).count
    if count ==0 :
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
    
    db.commit()
    
init_db()


@app.get("/products")
def get_all_products(db:Session = Depends(get_db)): # Dependency Injection
    db_products = db.query(database_models.Product).all() 
    return db_products

@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)): # Dependency Injection
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        return db_product       
    return {"error": "Product not found"}

@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):  #Dependency Injection
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return "product Added successfully"

@app.put("/products/{id}")
def update_product(id: int,Product: Product,db: Session = Depends(get_db)):  #Dependency Injection
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db_product.name = Product.name
        db_product.description = Product.description
        db_product.price = Product.price
        db_product.quantity = Product.quantity
        db.commit()
        return "Product updated successfully"
    else:
        return {"error": "Product not found"}
    

@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):  #Dependency Injection
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "Product deleted successfully"
    else:
        return {"error": "Product not found"}