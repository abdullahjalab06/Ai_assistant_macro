import os

from db.database import Chunk, Session
from rag.embeddings import create_embedding

# المسافة: 0 = نفس المعنى. كل ما صغّرت الرقم صار البحث أصعب. اضبطه بأسئلة حقيقية
MAX_DISTANCE = float(os.getenv("MAX_DISTANCE", "0.4"))


def search_question(question, company_id, max_distance=MAX_DISTANCE):
    """يرجّع أقرب 4 قطع من بيانات هالشركة بس، أو None إذا ما في شي قريب."""
    distance = Chunk.embedding.cosine_distance(create_embedding(question))
    with Session() as session:
        rows = (session.query(Chunk.content)
                .filter(Chunk.company_id == company_id, distance <= max_distance)
                .order_by(distance)
                .limit(4)
                .all())
    return "\n\n".join(row.content for row in rows) or None
