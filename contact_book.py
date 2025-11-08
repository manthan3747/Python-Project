#Project Definition: Create Contact Book using Python Description: 
#A contact book is a handy tool to keep all your contacts in one place.
#This python project will allow you to create a contact book and add, edit, and delete contacts.
#In addition, you'll be able to view all your contacts and their details in one place. 
#This project is perfect for anyone who wants to keep their contacts organised and accessible.

import sys
import json
import os
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTableView, QPushButton, 
    QVBoxLayout, QWidget, QHBoxLayout, QLabel, QLineEdit, QMessageBox, 
    QCheckBox, QTextEdit, QDialog)
from PyQt5.QtCore import Qt, QAbstractTableModel

#styles
class AppStyles:
    @staticmethod
    def get_global_style():
        return """
        QApplication{font-family:Arial,sans-serif;font-size:13px}
        QPushButton{padding:10px 15px;border:none;border-radius:5px;
            font-weight:bold;min-width:80px}
        QHeaderView::section{background-color:#2196F3;color:white;
            padding:10px;border:none;font-weight:bold}
        """

# Model 
class Contact:
    def __init__(self, name="", phone="", email="", address="", 
                 company="", notes="", contact_id=None):
        self.id = contact_id if contact_id else int(datetime.now().timestamp()*1000000)
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        self.company = company
        self.notes = notes
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.created_date = ts
        self.modified_date = ts

    def update(self, **kwargs):
        for k, v in kwargs.items():
            if hasattr(self, k):
                setattr(self, k, v)
        self.modified_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def validate(self):
        if not self.name.strip():
            return False, "Name is required"
        return True, ""

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'phone': self.phone, 
            'email': self.email, 'address': self.address, 'company': self.company,
            'notes': self.notes, 'created_date': self.created_date, 
            'modified_date': self.modified_date
        }

    @classmethod
    def from_dict(cls, d):
        c = cls(d.get('name',''), d.get('phone',''), d.get('email',''),
                d.get('address',''), d.get('company',''), d.get('notes',''), 
                d.get('id'))
        c.created_date = d.get('created_date', c.created_date)
        c.modified_date = d.get('modified_date', c.modified_date)
        return c

class ContactManager:
    def __init__(self, data_file="contacts.json"):
        self.data_file = data_file
        self.contacts = []
        self.load_contacts()

    def load_contacts(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.contacts = [Contact.from_dict(c) for c in data]
            except:
                self.contacts = []
        else:
            self.contacts = []

    def save_contacts(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump([c.to_dict() for c in self.contacts], f, indent=2)
            return True
        except:
            return False

    def add_contact(self, contact):
        ok, err = contact.validate()
        if not ok:
            raise ValueError(err)
        self.contacts.append(contact)
        return self.save_contacts()

    def update_contact(self, contact_id, **kwargs):
        c = self.find_contact_by_id(contact_id)
        if not c:
            return False
        c.update(**kwargs)
        ok, err = c.validate()
        if not ok:
            raise ValueError(err)
        return self.save_contacts()

    def delete_contact(self, contact_id):
        c = self.find_contact_by_id(contact_id)
        if c:
            self.contacts.remove(c)
            return self.save_contacts()
        return False

    def find_contact_by_id(self, contact_id):
        for c in self.contacts:
            if c.id == contact_id:
                return c
        return None

    def search_contacts(self, query):
        q = query.lower()
        results = []
        for c in self.contacts:
            if (q in c.name.lower() or q in c.phone.lower() or 
                q in c.email.lower() or q in c.company.lower()):
                results.append(c)
        return results

    def get_all_contacts(self):
        return sorted(self.contacts, key=lambda x: x.name.lower())

#Qt Table Model
class ContactTableModel(QAbstractTableModel):
    def __init__(self, contacts=None):
        super().__init__()
        self.contacts = contacts or []
        self.headers = ["Name", "Phone", "Email", "Company", "Address"]

    def rowCount(self, parent=None):
        return len(self.contacts)
    
    def columnCount(self, parent=None):
        return len(self.headers)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        if role == Qt.DisplayRole:
            c = self.contacts[index.row()]
            col = index.column()
            vals = [c.name, c.phone, c.email, c.company, c.address]
            return vals[col]
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.headers[section]
        return None

    def setContacts(self, contacts):
        self.beginResetModel()
        self.contacts = contacts
        self.endResetModel()

    def getContact(self, row):
        if 0 <= row < len(self.contacts):
            return self.contacts[row]
        return None

#edit functions
class ContactDialog(QDialog):
    def __init__(self, parent=None, contact=None, title="Add Contact"):
        super().__init__(parent)
        self.contact = contact
        self.is_editing = contact is not None
        self.setWindowTitle(title)
        self.setFixedSize(400, 450)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Edit Contact" if self.is_editing else "Add New Contact")
        title.setStyleSheet("font-size:16px;font-weight:bold;color:#2196F3;")
        layout.addWidget(title)

        # Name
        layout.addWidget(QLabel("Name *"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter name (required)")
        layout.addWidget(self.name_input)

        # Phone
        layout.addWidget(QLabel("Phone"))
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Enter phone number")
        layout.addWidget(self.phone_input)

        # Email
        layout.addWidget(QLabel("Email"))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter email address")
        layout.addWidget(self.email_input)

        # Company
        layout.addWidget(QLabel("Company"))
        self.company_input = QLineEdit()
        self.company_input.setPlaceholderText("Enter company name")
        layout.addWidget(self.company_input)

        # Address
        layout.addWidget(QLabel("Address"))
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Enter address")
        layout.addWidget(self.address_input)

        # Notes
        layout.addWidget(QLabel("Notes"))
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Additional notes...")
        self.notes_input.setMaximumHeight(80)
        layout.addWidget(self.notes_input)

        # Buttons
        btns = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color:green;color:white;padding:8px;")
        save_btn.clicked.connect(self.save_contact)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color:gray;color:white;padding:8px;")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)
        
        if self.is_editing:
            self._load()

    def _load(self):
        self.name_input.setText(self.contact.name)
        self.phone_input.setText(self.contact.phone)
        self.email_input.setText(self.contact.email)
        self.company_input.setText(self.contact.company)
        self.address_input.setText(self.contact.address)
        self.notes_input.setText(self.contact.notes)

    def save_contact(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Name is required!")
            return

        if self.is_editing:
            self.contact.name = name
            self.contact.phone = self.phone_input.text().strip()
            self.contact.email = self.email_input.text().strip()
            self.contact.company = self.company_input.text().strip()
            self.contact.address = self.address_input.text().strip()
            self.contact.notes = self.notes_input.toPlainText().strip()
        else:
            self.contact = Contact(
                name=name,
                phone=self.phone_input.text().strip(),
                email=self.email_input.text().strip(),
                address=self.address_input.text().strip(),
                company=self.company_input.text().strip(),
                notes=self.notes_input.toPlainText().strip()
            )
        self.accept()

    def get_contact(self):
        return self.contact

#interface
class ContactBook(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("My Contact Book")
        self.setGeometry(200, 200, 900, 500)
        self.contact_manager = ContactManager()
        self.table_model = ContactTableModel(self.contact_manager.get_all_contacts())
        self._build_ui()
        self._load_all()

    def _build_ui(self):
        main = QWidget()
        self.setCentralWidget(main)
        root = QVBoxLayout(main)
        
        # Title
        title = QLabel("My Contact Book")
        title.setStyleSheet("font-size:20px;font-weight:bold;color:#2196F3;")
        root.addWidget(title)

        # Search
        srow = QHBoxLayout()
        srow.addWidget(QLabel("Search:"))
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Type name, phone, or email...")
        self.search_box.textChanged.connect(self._on_search)
        srow.addWidget(self.search_box)
        root.addLayout(srow)

        # Buttons
        brow = QHBoxLayout()
        self.add_btn = QPushButton("Add Contact")
        self.add_btn.setStyleSheet("background-color:green;color:white;padding:10px;")
        self.add_btn.clicked.connect(self._add)
        
        self.edit_btn = QPushButton("Edit Contact")
        self.edit_btn.setStyleSheet("background-color:orange;color:white;padding:10px;")
        self.edit_btn.clicked.connect(self._edit)
        self.edit_btn.setEnabled(False)
        
        self.delete_btn = QPushButton("Delete Contact")
        self.delete_btn.setStyleSheet("background-color:red;color:white;padding:10px;")
        self.delete_btn.clicked.connect(self._delete)
        self.delete_btn.setEnabled(False)
        
        self.select_all_checkbox = QCheckBox("Select All")
        self.select_all_checkbox.stateChanged.connect(self._toggle_select_all)
        
        brow.addWidget(self.add_btn)
        brow.addWidget(self.edit_btn)
        brow.addWidget(self.delete_btn)
        brow.addWidget(self.select_all_checkbox)
        brow.addStretch()
        root.addLayout(brow)

        # Table
        self.table = QTableView()
        self.table.setModel(self.table_model)
        self.table.setSelectionBehavior(QTableView.SelectRows)
        self.table.setSelectionMode(QTableView.ExtendedSelection)
        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)
        self.table.doubleClicked.connect(self._edit)
        root.addWidget(self.table)

        # Status
        self.status_label = QLabel("Total Contacts: 0")
        self.status_label.setStyleSheet("background-color:#2196F3;color:white;padding:5px;")
        root.addWidget(self.status_label)

    #slection functions
    def _toggle_select_all(self, state):
        self.table.selectionModel().blockSignals(True)
        if state == Qt.Checked:
            self.table.selectAll()
        else:
            self.table.clearSelection()
        self.table.selectionModel().blockSignals(False)
        self._update_btns()

    def _on_selection_changed(self, *args):
        self._update_btns()
        selected = len(self.table.selectionModel().selectedRows())
        total = self.table_model.rowCount()
        
        self.select_all_checkbox.blockSignals(True)
        if selected == 0:
            self.select_all_checkbox.setChecked(False)
        elif selected == total and total > 0:
            self.select_all_checkbox.setChecked(True)
        else:
            self.select_all_checkbox.setChecked(False)
        self.select_all_checkbox.blockSignals(False)

    def _update_btns(self):
        selected = self.table.selectionModel().selectedRows()
        n = len(selected)
        if n == 0:
            self.edit_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
        elif n == 1:
            self.edit_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)
        else:
            self.edit_btn.setEnabled(False)
            self.delete_btn.setEnabled(True)

    #CRUD Operations
    def _add(self):
        dlg = ContactDialog(self, title="Add New Contact")
        if dlg.exec_():
            new_contact = dlg.get_contact()
            try:
                self.contact_manager.add_contact(new_contact)
                self._load_all()
                QMessageBox.information(self, "Success", "Contact added!")
            except ValueError as e:
                QMessageBox.warning(self, "Error", str(e))

    def _edit(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Info", "Please select a contact to edit")
            return
        if len(selected) > 1:
            QMessageBox.information(self, "Info", "Please select only ONE contact")
            return

        row = selected[0].row()
        contact = self.table_model.getContact(row)
        if not contact:
            return

        dlg = ContactDialog(self, contact, "Edit Contact")
        if dlg.exec_():
            updated = dlg.get_contact()
            try:
                self.contact_manager.update_contact(
                    updated.id, name=updated.name, phone=updated.phone,
                    email=updated.email, company=updated.company,
                    address=updated.address, notes=updated.notes
                )
                self._load_all()
                QMessageBox.information(self, "Success", "Contact updated!")
            except ValueError as e:
                QMessageBox.warning(self, "Error", str(e))

    def _delete(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Info", "Select contact to delete")
            return

        to_delete = []
        for idx in selected:
            c = self.table_model.getContact(idx.row())
            if c:
                to_delete.append(c)

        if not to_delete:
            return

        if len(to_delete) == 1:
            msg = f"Delete contact '{to_delete[0].name}'?"
        else:
            names = ", ".join([c.name for c in to_delete[:3]])
            if len(to_delete) > 3:
                names += f", and {len(to_delete)-3} more"
            msg = f"Delete {len(to_delete)} contacts?\n{names}"

        reply = QMessageBox.question(self, "Confirm", msg, 
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            count = 0
            for c in to_delete:
                if self.contact_manager.delete_contact(c.id):
                    count += 1
            self._load_all()
            if count == 1:
                QMessageBox.information(self, "Success", "Contact deleted!")
            else:
                QMessageBox.information(self, "Success", f"Deleted {count} contacts!")

    # Search function
    def _on_search(self, text):
        self.select_all_checkbox.blockSignals(True)
        if text.strip():
            results = self.contact_manager.search_contacts(text)
            self.table_model.setContacts(results)
            self.status_label.setText(f"Found: {len(results)} contacts")
        else:
            self.contact_manager.load_contacts()
            all_contacts = self.contact_manager.get_all_contacts()
            self.table_model.setContacts(all_contacts)
            self.status_label.setText(f"Total Contacts: {len(all_contacts)}")
        self.select_all_checkbox.setChecked(False)
        self.select_all_checkbox.blockSignals(False)

    def _load_all(self):
        self.select_all_checkbox.blockSignals(True)
        self.contact_manager.load_contacts()
        all_contacts = self.contact_manager.get_all_contacts()
        self.table_model.setContacts(all_contacts)
        self.status_label.setText(f"Total Contacts: {len(all_contacts)}")
        self.select_all_checkbox.setChecked(False)
        self.select_all_checkbox.blockSignals(False)
        self.table.clearSelection()

# ----------------------------- Entry -----------------------------
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Contact Book")
    app.setStyleSheet(AppStyles.get_global_style())
    window = ContactBook()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()