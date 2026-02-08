from fastapi_filter.contrib.sqlalchemy import Filter
from typing import Optional
from db1.model.models import User,Post



class UserFilter(Filter):
    username__ilike:Optional[str]=None
    email__ilike:Optional[str]=None
    class Constants(Filter.Constants):
        model=User
class PostFilter(Filter):
    title__ilike:Optional[str]=None
    content__ilike:Optional[str]=None
    author_id__eq:Optional[int]=None
    class Constants(Filter.Constants):
        model=Post
