import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import configparser
import os

class IniEditorApp:
    def __init__(self, root):
        self.root = root
        self.config = configparser.ConfigParser()
        self.config_file = os.path.expanduser("~") + '/settings.ini'  # 设置文件的路径
        self.current_ini_file = None  # 用于跟踪当前加载的INI文件
        self.entries = {}  # 用于存储每个键的选定值

        # 设置主窗口
        self.root.title("INI文件编辑器")
        self.root.geometry("800x800")

        # 创建树状视图的框架
        self.tree_frame = tk.Frame(root)
        self.tree_frame.pack(side='left', fill='both', expand=True)

        # 创建树状视图以显示INI文件的部分
        self.tree = ttk.Treeview(self.tree_frame)
        self.tree.pack(side='left', fill='both', expand=True)

        # 创建树状视图的滚动条
        self.tree_scroll = ttk.Scrollbar(self.tree_frame, orient='vertical', command=self.tree.yview)
        self.tree_scroll.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=self.tree_scroll.set)

        # 创建键值对的框架
        self.input_frame = tk.Frame(root)
        self.input_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        # 创建按钮
        self.load_button = tk.Button(root, text="加载INI文件", command=self.load_file_dialog)
        self.load_button.pack(pady=5)

        self.save_button = tk.Button(root, text="保存更改", command=self.save_changes)
        self.save_button.pack(pady=5)

        # 初始化后加载设置
        self.load_settings()

    def load_file_dialog(self):
        file_path = filedialog.askopenfilename(filetypes=[("INI文件", "*.ini")])
        if file_path:
            self.load_ini_file(file_path)
            self.save_settings(file_path)

    def load_ini_file(self, ini_file):
        if not os.path.isfile(ini_file):
            messagebox.showerror("错误", "所选文件不存在。")
            return

        self.config.read(ini_file)
        self.current_ini_file = ini_file
        self.tree.delete(*self.tree.get_children())  # 清除之前的数据
        self.populate_tree()

    def populate_tree(self):
        for section in self.config.sections():
            section_id = self.tree.insert('', 'end', text=section, open=True)
            for key in self.config[section]:
                value = self.config[section][key]
                self.tree.insert(section_id, 'end', text=key, values=(value,))

        # 绑定树状视图的选择事件
        self.tree.bind('<<TreeviewSelect>>', self.on_item_select)

    def on_item_select(self, event):
        self.display_key_values()

    def display_key_values(self):
        # 清除之前的输入字段
        for widget in self.input_frame.winfo_children():
            widget.destroy()

        selected_item = self.tree.selection()
        if selected_item:
            selected_section = self.tree.parent(selected_item[0])
            if selected_section:
                section = self.tree.item(selected_section)['text']
                keys = [item for item in self.tree.get_children(selected_section)]

                self.entries = {}  # 重置条目字典
                
                for key in keys:
                    key_text = self.tree.item(key)['text']
                    value = self.config.get(section, key_text, fallback='')

                    # 为每个键创建标签
                    tk.Label(self.input_frame, text=f"{key_text}:").pack(anchor='w')

                    # 单选按钮的框架
                    rb_frame = tk.Frame(self.input_frame)
                    rb_frame.pack(anchor='w')

                    # 创建10个单选按钮用于值选择（1到10）
                    selected_value = tk.StringVar(value=value)
                    for i in range(1, 11):
                        rb = tk.Radiobutton(rb_frame, text=str(i), variable=selected_value, value=str(i),
                                           command=lambda k=key_text, v=selected_value: self.auto_save_changes(section, k, v))
                        rb.pack(side='left')

                    # 将选定值存储在字典中
                    self.entries[key_text] = selected_value

    def auto_save_changes(self, section_name, key_text, selected_value):
        new_value = selected_value.get()
        self.config.set(section_name, key_text, new_value)
        with open(self.current_ini_file, 'w') as configfile:
            self.config.write(configfile)

    def save_changes(self):
        if not hasattr(self, 'current_ini_file'):
            messagebox.showwarning("文件未加载", "请先加载一个INI文件。")
            return

        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("选择错误", "请选择一个有效的部分进行编辑。")
            return

        selected_section = self.tree.parent(selected_item[0])
        if not selected_section:
            messagebox.showwarning("选择错误", "请选择一个有效的部分进行编辑。")
            return
        
        section_name = self.tree.item(selected_section)['text']

        for key_text, selected_value in self.entries.items():
            new_value = selected_value.get()
            self.config.set(section_name, key_text, new_value)

        with open(self.current_ini_file, 'w') as configfile:
            self.config.write(configfile)
        messagebox.showinfo("保存", "更改已成功保存！")

    def save_settings(self, file_path):
        settings = configparser.ConfigParser()
        settings['DEFAULT'] = {'last_opened_file': file_path}
        with open(self.config_file, 'w') as configfile:
            settings.write(configfile)

    def load_settings(self):
        if os.path.isfile(self.config_file):
            settings = configparser.ConfigParser()
            settings.read(self.config_file)
            self.last_opened_file = settings.get('DEFAULT', 'last_opened_file', fallback=None)
            if self.last_opened_file:
                self.load_ini_file(self.last_opened_file)

if __name__ == "__main__":
    root = tk.Tk()
    app = IniEditorApp(root)
    root.mainloop()
