"""Try Pearson official and XtremePapers URLs for the June 2016 WPH02 QP+MS."""
import time

import fitz
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
PEARSON = ("https://qualifications.pearson.com/content/dam/pdf/"
           "International%20Advanced%20Level/Physics/2013/Exam%20materials/")
XTREME = "https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/2016%20Jun"

QP_CANDIDATES = [
    PEARSON + "WPH02_01_que_20160609.pdf",
    PEARSON + "WPH02_01_que_20160610.pdf",
    XTREME + "/Question%20paper/Question-paper-Unit2%28WPH02%29-June2016.pdf",
    XTREME + "/Question-paper/Question-paper-Unit2%28WPH02%29-June2016.pdf",
    XTREME + "/Question%20paper/Question%20paper-Unit2%28WPH02%29-June2016.pdf",
    XTREME + "/Question%20paper/Question%20Paper-Unit2%28WPH02%29-June2016.pdf",
]
MS_CANDIDATES = [
    PEARSON + "WPH02_01_rms_20160817.pdf",
    PEARSON + "WPH02_01_rms_20160818.pdf",
    PEARSON + "WPH02_01_rms_20160824.pdf",
    PEARSON + "WPH02_01_rms_20160825.pdf",
    XTREME + "/Mark-scheme/Markscheme-Unit2%28WPH02%29-June2016.pdf",
    XTREME + "/Mark%20scheme/Markscheme-Unit2%28WPH02%29-June2016.pdf",
]


def get(urls):
    for u in urls:
        try:
            r = requests.get(u, headers={"User-Agent": UA}, timeout=60)
            print("  ", r.status_code, len(r.content), u[:110])
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                return r.content, u
            if r.status_code == 403 and len(r.content) > 100000:
                print("     403 but big body, checking pdf magic...")
                if r.content[:4] == b"%PDF":
                    return r.content, u
        except Exception as e:
            print("   ERR", str(e)[:60], u[:80])
        time.sleep(1.2)
    return None, None


for name, cands in (("QP", QP_CANDIDATES), ("MS", MS_CANDIDATES)):
    data, url = get(cands)
    if data is None:
        print(name, "FAILED everywhere")
        continue
    d = fitz.open(stream=data, filetype="pdf")
    t = "".join(p.get_text() for p in d)
    print(name, "->", len(d), "pages, from", url)
    if name == "QP":
        assert "WPH02/01" in t and "P46651A" in t
        open("work/qp-archive/wph02/wph02-2016-june.pdf", "wb").write(data)
        print("   saved work/qp-archive/wph02/wph02-2016-june.pdf")
    else:
        assert "WPH02_01" in t
        open("work/sources/wph02-2016-june-ms.pdf", "wb").write(data)
        print("   saved work/sources/wph02-2016-june-ms.pdf")
