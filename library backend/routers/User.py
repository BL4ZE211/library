from fastapi import Body, status , HTTPException,APIRouter
from database import get_db
from sqlalchemy.orm import Session
import schema
import models
from service import recommendationService
from fastapi.params import Depends
import utils , Oauth2
router = APIRouter(
    prefix="/Users",tags=["Users"]
)

@router.post("/",status_code=status.HTTP_201_CREATED)
def create_user(user: schema.CreateUser = Body(...),db : Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User with email {user.email} already exists"
        )

    hashed_password = utils.hash_password(user.password)

    user_data = user.dict()
    user_data["password"] = hashed_password

    new_user = models.User(**user_data)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "id": new_user.id,
        "email": new_user.email
    }

# @router.get("/",response_model=list[schema.UserResponse])
# def get_users(db:Session = Depends(get_db)):
#     return db.query(models.User).all()

# @router.get("/{id}",response_model=schema.UserResponse)
# def get_user_by_email(id : int , db : Session = Depends(get_db)):
#     user = db.query(models.User).filter(models.User.id == id).first()
#     if not user:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f"User with id: {id} was not found")
#     return user


@router.post("/login")
def login(user_req : schema.Login , db : Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_req.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"User with email {user_req.email} not found")
    if not  utils.verify_password(user_req.password,user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect password")
    return {"access_token": Oauth2.create_jwt({"user_id": user.id}),"token_type":"bearer"}
