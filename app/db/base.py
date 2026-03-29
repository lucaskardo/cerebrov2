from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here so SQLAlchemy metadata is populated for create_all
import app.models.belief_update  # noqa: F401, E402
import app.models.brief_context_snapshot  # noqa: F401, E402
import app.models.business  # noqa: F401, E402
import app.models.content_brief  # noqa: F401, E402
import app.models.content_draft  # noqa: F401, E402
import app.models.content_opportunity  # noqa: F401, E402
import app.models.customer_language  # noqa: F401, E402
import app.models.evidence  # noqa: F401, E402
import app.models.founder_belief  # noqa: F401, E402
import app.models.founder_feedback  # noqa: F401, E402
import app.models.founder_preference  # noqa: F401, E402
import app.models.pain_point  # noqa: F401, E402
import app.models.product  # noqa: F401, E402
import app.models.product_claim  # noqa: F401, E402
import app.models.segment  # noqa: F401, E402
