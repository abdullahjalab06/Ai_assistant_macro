import os

from db.database import CompaniesData, Session
from rag.embeddings import index_file
from rag.filereader import extract_text


def upload_file(company_id, file_path):
    """يقرأ الملف ويحفظه مع قطعه. ملف بنفس الاسم بيحل محل القديم.
    كله بعملية وحدة: يا بينحفظ الملف مع كل قطعه، يا ما بينحفظ شي."""
    text = extract_text(file_path)
    if not text:
        raise ValueError("ما لقيت نص بالملف. إذا كان PDF مصوّر لازم يتحول لنص أول.")

    file_name = os.path.basename(file_path)
    with Session.begin() as session:
        session.query(CompaniesData).filter_by(
            company_id=company_id, file_name=file_name).delete()

        new_file = CompaniesData(
            company_id=company_id,
            file_name=file_name,
            file_type=os.path.splitext(file_path)[1].lower(),
            file_path=file_path,
            content=text,
        )
        session.add(new_file)
        session.flush()  # حتى ياخد الملف رقمه
        return index_file(session, company_id, new_file.id, text)


def get_company_files(company_id):
    with Session() as session:
        files = session.query(CompaniesData).filter_by(
            company_id=company_id).order_by(CompaniesData.id).all()
        return [(f.id, f.file_name) for f in files]


def delete_company_file(company_id, file_id):
    """حذف الملف من مكان واحد، وPostgreSQL بيحذف قطعه لحاله."""
    with Session.begin() as session:
        return session.query(CompaniesData).filter_by(
            company_id=company_id, id=file_id).delete() > 0
