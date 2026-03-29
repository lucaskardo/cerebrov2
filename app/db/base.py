from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here so SQLAlchemy metadata is populated for create_all
import app.models.business  # noqa: F401, E402
import app.models.pain_point  # noqa: F401, E402
import app.models.product  # noqa: F401, E402
import app.models.product_claim  # noqa: F401, E402
import app.models.segment  # noqa: F401, E402
