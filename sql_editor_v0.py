import tkinter as tk

from tkinter import messagebox

import re

import os


 

# -------------------- 초기 설정 및 전체화면 --------------------

root = tk.Tk()

root.title("Oracle SQL 도우미 (다중 플레이스홀더 + 버튼 삭제 + 파일 저장/목록 + 동일 크기 그리드)")

# Windows 최대화(다른 OS는 예외 시 전체화면 대체)

try:

    root.state("zoomed")

except Exception:

    root.attributes("-fullscreen", True)


 

# -------------------- 파일 저장/로드 유틸 --------------------

TEMP_DIR = r"C:\TEMP"

INVALID_CHARS = r'<>:"/\|?*'


 

def ensure_temp_dir():

    try:

        os.makedirs(TEMP_DIR, exist_ok=True)

    except Exception as e:

        messagebox.showerror("오류", f"{TEMP_DIR} 디렉터리를 생성할 수 없습니다.\n{e}")


 

def sanitize_filename(name: str) -> str:

    s = name.strip()

    for ch in INVALID_CHARS:

        s = s.replace(ch, "_")

    return s


 

def get_sql_path_by_name(name: str) -> str:

    fname = sanitize_filename(name) + ".sql"

    return os.path.join(TEMP_DIR, fname)


 

def save_sql_to_file(name: str, query: str):

    ensure_temp_dir()

    path = get_sql_path_by_name(name)

    try:

        with open(path, "w", encoding="utf-8") as f:

            f.write(query)

    except Exception as e:

        messagebox.showerror("오류", f"SQL을 파일로 저장하는 중 오류가 발생했습니다.\n{e}")

        return False

    return True


 

def load_saved_sql_names() -> list:

    ensure_temp_dir()

    names = []

    try:

        for fn in os.listdir(TEMP_DIR):

            if fn.lower().endswith(".sql"):

                names.append(os.path.splitext(fn)[0])

    except Exception as e:

        messagebox.showerror("오류", f"{TEMP_DIR}에서 파일을 로드하는 중 오류가 발생했습니다.\n{e}")

    return sorted(names)


 

def load_sql_by_name(name: str) -> str:

    path = get_sql_path_by_name(name)

    try:

        with open(path, "r", encoding="utf-8") as f:

            return f.read()

    except Exception as e:

        messagebox.showerror("오류", f"파일을 읽는 중 오류가 발생했습니다.\n{e}")

        return ""


 

# -------------------- 유틸 --------------------

PLACEHOLDER_PATTERN = re.compile(r"#([0-9A-Za-z_가-힣]+)")


 

def find_placeholders(sql_text: str):

    return list(dict.fromkeys(m.group(1) for m in PLACEHOLDER_PATTERN.finditer(sql_text)))


 

def replace_placeholders(sql_text: str, values: dict):

    def repl(m):

        name = m.group(1)

        return values.get(name, m.group(0))

    return PLACEHOLDER_PATTERN.sub(repl, sql_text)


 

def clear_children(widget):

    for w in widget.winfo_children():

        w.destroy()


 

# -------------------- 상단 버튼바 --------------------

btn_bar = tk.Frame(root)

btn_bar.pack(anchor="w", fill="x", padx=8, pady=6)


 

btn_dict = {}  # {버튼이름: 버튼위젯}


 

def add_button(name: str, query: str):

    if not name:

        messagebox.showwarning("확인", "버튼 이름을 입력하세요.")

        return

    if name in btn_dict:

        messagebox.showwarning("확인", f"이미 '{name}' 버튼이 있습니다.")

        return

    btn = tk.Button(btn_bar, text=name, command=lambda q=query: show_sql(q))

    btn.pack(side="left", padx=4, pady=4)

    btn_dict[name] = btn


 

def delete_button():

    name = ent_del.get().strip()

    if name in btn_dict:

        btn_dict[name].destroy()

        del btn_dict[name]

        messagebox.showinfo("완료", f"'{name}' 버튼을 삭제했습니다.")

    else:

        messagebox.showwarning("경고", f"'{name}' 버튼이 존재하지 않습니다.")

    ent_del.delete(0, tk.END)


 

# -------------------- 미리보기(원본) --------------------

frm_out1 = tk.LabelFrame(root, text="SQL 미리보기 (원본)")

frm_out1.pack(fill="both", expand=True, padx=8, pady=6)

txt_sql_in = tk.Text(frm_out1, height=8)

txt_sql_in.pack(fill="both", expand=True, padx=6, pady=6)


 

# -------------------- 플레이스홀더 입력 --------------------

frm_ph = tk.LabelFrame(root, text="플레이스홀더 입력 (#name 규칙)")

frm_ph.pack(fill="x", padx=8, pady=6)


 

ph_entries = {}


 

def build_placeholder_inputs(sql_text: str):

    clear_children(frm_ph)

    ph_entries.clear()


 

    names = find_placeholders(sql_text)

    if not names:

        tk.Label(frm_ph, text="플레이스홀더(#name)가 없습니다.").pack(anchor="w", padx=6, pady=4)

        btn_apply.config(state="disabled")

        return


 

    row = 0

    for name in names:

        tk.Label(frm_ph, text=f"#{name}").grid(row=row, column=0, sticky="w", padx=6, pady=4)

        ent = tk.Entry(frm_ph, width=30)

        ent.grid(row=row, column=1, sticky="w", padx=4, pady=4)

        ph_entries[name] = ent

        row += 1


 

    btn_apply.config(state="normal")


 

# -------------------- 치환 미리보기 --------------------

frm_out2 = tk.LabelFrame(root, text="치환된 SQL 미리보기 (아래)")

frm_out2.pack(fill="both", expand=True, padx=8, pady=6)

txt_sql_out = tk.Text(frm_out2, height=8)

txt_sql_out.pack(fill="both", expand=True, padx=6, pady=6)


 

def show_sql(query: str):

    txt_sql_in.delete("1.0", tk.END)

    txt_sql_in.insert(tk.END, query)

    build_placeholder_inputs(query)


 

def apply_preview():

    original = txt_sql_in.get("1.0", tk.END)

    values = {name: ent.get() for name, ent in ph_entries.items()}

    modified = replace_placeholders(original, values)

    txt_sql_out.delete("1.0", tk.END)

    txt_sql_out.insert(tk.END, modified)


 

btn_apply = tk.Button(root, text="미리보기 적용(치환)", command=apply_preview, state="disabled")

btn_apply.pack(anchor="e", padx=8, pady=6)


 

# -------------------- 새 SQL 등록 + 등록된 SQL 선택(오른쪽, 동일 크기) --------------------

frm_new_and_list = tk.Frame(root)

frm_new_and_list.pack(fill="both", expand=True, padx=8, pady=6)


 

# 좌우 컬럼을 동일 너비로 확장(uniform 동일 설정)

frm_new_and_list.grid_columnconfigure(0, weight=1, uniform="cols")

frm_new_and_list.grid_columnconfigure(1, weight=1, uniform="cols")

# 세로로도 동일하게 확장

frm_new_and_list.grid_rowconfigure(0, weight=1)


 

# 좌측: 새 SQL 등록

frm_new = tk.LabelFrame(frm_new_and_list, text="새 SQL 등록 (상단 버튼바 끝에 추가)", padx=8, pady=8)

frm_new.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)


 

tk.Label(frm_new, text="버튼 이름").grid(row=0, column=0, sticky="w")

ent_name = tk.Entry(frm_new, width=25)

ent_name.grid(row=0, column=1, padx=6, pady=4, sticky="w")


 

tk.Label(frm_new, text="SQL 문장").grid(row=1, column=0, sticky="nw")

txt_newsql = tk.Text(frm_new, height=6)

txt_newsql.grid(row=1, column=1, padx=6, pady=4, sticky="nsew")


 

# 내부 그리드 확장(텍스트 박스가 프레임 내에서 늘어나게)

frm_new.grid_columnconfigure(1, weight=1)

frm_new.grid_rowconfigure(1, weight=1)


 

def on_add_sql():

    name = ent_name.get().strip()

    query = txt_newsql.get("1.0", tk.END).strip()

    if not name or not query:

        messagebox.showwarning("확인", "버튼 이름과 SQL을 모두 입력하세요.")

        return


 

    # 버튼 추가

    add_button(name, query)


 

    # 파일 저장

    ok = save_sql_to_file(name, query)

    if ok:

        messagebox.showinfo("완료", f"'{name}' SQL을 {TEMP_DIR}에 저장했습니다.")

        refresh_saved_list()

    # 입력창 초기화

    ent_name.delete(0, tk.END)

    txt_newsql.delete("1.0", tk.END)


 

tk.Button(frm_new, text="추가", command=on_add_sql).grid(row=2, column=1, sticky="e", pady=6)


 

# 우측: 등록된 SQL 선택 리스트

frm_list = tk.LabelFrame(frm_new_and_list, text="등록된 SQL 선택 (C:\TEMP)", padx=8, pady=8)

frm_list.grid(row=0, column=1, sticky="nsew", padx=4, pady=4)


 

lst_saved = tk.Listbox(frm_list)

lst_saved.pack(fill="both", expand=True, padx=4, pady=4)


 

def refresh_saved_list():

    lst_saved.delete(0, tk.END)

    names = load_saved_sql_names()

    for n in names:

        lst_saved.insert(tk.END, n)


 

def on_saved_double_click(event):

    sel = lst_saved.curselection()

    if not sel:

        return

    name = lst_saved.get(sel[0])

    sql = load_sql_by_name(name)

    if not sql:

        return

    show_sql(sql)  # 미리보기(원본) 및 플레이스홀더 UI 업데이트


 

lst_saved.bind("<Double-Button-1>", on_saved_double_click)


 

# -------------------- 버튼 삭제 --------------------

frm_del = tk.LabelFrame(root, text="상단 버튼 삭제", padx=8, pady=8)

frm_del.pack(fill="x", padx=8, pady=6)


 

tk.Label(frm_del, text="삭제할 버튼 이름").grid(row=0, column=0, sticky="w")

ent_del = tk.Entry(frm_del, width=25)

ent_del.grid(row=0, column=1, padx=6, pady=4, sticky="w")


 

tk.Button(frm_del, text="삭제", command=delete_button).grid(row=0, column=2, padx=6)


 

# -------------------- 초기 버튼 등록 --------------------

example_sql = """SELECT *

FROM Gonje

WHERE Code1 = '#code1'

AND Code2 = '#code2'

AND Dept = '#dept'

AND Region = '#region'

AND Start_Date >= TO_DATE('#start_date', 'YYYYMMDD')

AND End_Date < TO_DATE('#end_date', 'YYYYMMDD') + 1;"""


 

add_button("공제(6플레이스홀더)", example_sql)

show_sql(example_sql)


 

# 시작 시 C:\TEMP 목록 로드

refresh_saved_list()


 

root.mainloop()


 