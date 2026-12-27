"""أوامر إدارة النظام:

python manage.py init                      إنشاء الجداول وإضافة ماكرو (مرة وحدة)
python manage.py upload 4 "C:\\path\\file.docx"   رفع ملف
python manage.py files 4                   عرض ملفات الشركة
python manage.py delete 4 7                حذف الملف رقم 7
python manage.py ask 4 "إيش عندكم؟"        تجربة سؤال بدون أفاتار
python manage.py search 4 "شاشات داخلية"   شو القطع اللي بيلاقيها البحث
"""
import sys

from sqlalchemy import text


def init():
    from db.database import Companies, Session, create_tables
    create_tables()
    with Session.begin() as session:
        if session.get(Companies, 4) is None:
            session.add(Companies(id=4, name="Macro", business_type="LED Screens"))
            session.flush()
        session.execute(text(
            "SELECT setval('companies_id_seq', (SELECT max(id) FROM companies))"))
    print("الجداول جاهزة، وماكرو رقمها 4")


def main(args):
    if args == ["init"]:
        return init()
    if len(args) < 2:
        return print(__doc__)

    command, company_id, value = args[0], int(args[1]), " ".join(args[2:])
    if command == "files":
        from db.crudfiles import get_company_files
        for file_id, name in get_company_files(company_id) or [("-", "ما في ملفات")]:
            print(file_id, name)
    elif command == "upload" and value:
        from db.crudfiles import upload_file
        print("تم الحفظ. عدد القطع:", upload_file(company_id, value))
    elif command == "delete" and value:
        from db.crudfiles import delete_company_file
        print("انحذف" if delete_company_file(company_id, int(value)) else "ما لقيت هالملف")
    elif command == "ask" and value:
        from rag.llm import ask_ai
        print(ask_ai(value, company_id))
    elif command == "search" and value:
        from rag.retriever import search_question
        print(search_question(value, company_id) or "ما لقى شي قريب")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
