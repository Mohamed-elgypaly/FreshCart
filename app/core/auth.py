from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.core.config import settings
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    # Logic to fetch user from DB...
    return User(username=username)

def check_permissions(required_permissions: list[str]):
    def decorator(current_user: User = Depends(get_current_user)):
        # Simple RBAC check logic
        for perm in required_permissions:
            if perm not in current_user.permissions:
                 raise HTTPException(status_code=403, detail="Forbidden")
        return current_user
    return decorator
