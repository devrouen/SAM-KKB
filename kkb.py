import sys
import json
import uuid
import base64
from datetime import datetime
from io import BytesIO
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QLineEdit,
                             QListWidget, QTabWidget, QComboBox, QCheckBox,
                             QDialog, QDialogButtonBox, QTextEdit, QTableWidget,
                             QTableWidgetItem, QMessageBox, QFileDialog,
                             QScrollArea, QGroupBox, QRadioButton, QSpinBox,
                             QDoubleSpinBox, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor, QPalette, QPixmap, QImage
import qrcode
import cv2
from PIL import Image
from pyzbar import pyzbar


# ==================== DATA MODELS ====================

class Member:
    def __init__(self, name, member_id=None):
        self.id = member_id or str(uuid.uuid4())
        self.name = name
        self.total_paid = 0.0
        self.total_owed = 0.0
        self.net_balance = 0.0
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'total_paid': self.total_paid,
            'total_owed': self.total_owed,
            'net_balance': self.net_balance
        }
    
    @staticmethod
    def from_dict(data):
        member = Member(data['name'], data['id'])
        member.total_paid = data.get('total_paid', 0.0)
        member.total_owed = data.get('total_owed', 0.0)
        member.net_balance = data.get('net_balance', 0.0)
        return member


class PersonalItem:
    def __init__(self, member_id, item_name, item_cost):
        self.member_id = member_id
        self.item_name = item_name
        self.item_cost = float(item_cost)
    
    def to_dict(self):
        return {
            'member_id': self.member_id,
            'item_name': self.item_name,
            'item_cost': self.item_cost
        }
    
    @staticmethod
    def from_dict(data):
        return PersonalItem(data['member_id'], data['item_name'], data['item_cost'])


class ChangeReturn:
    def __init__(self, from_member_id, to_member_id, amount):
        self.from_member_id = from_member_id
        self.to_member_id = to_member_id
        self.amount = float(amount)
    
    def to_dict(self):
        return {
            'from_member_id': self.from_member_id,
            'to_member_id': self.to_member_id,
            'amount': self.amount
        }
    
    @staticmethod
    def from_dict(data):
        return ChangeReturn(data['from_member_id'], data['to_member_id'], data['amount'])


class Expense:
    def __init__(self, title, total_cost, expense_id=None):
        self.id = expense_id or str(uuid.uuid4())
        self.title = title
        self.total_cost = float(total_cost)
        self.paid_by = []  # List of {'member_id': id, 'amount': amount}
        self.shared_among = []  # List of member_ids
        self.personal_items = []
        self.change_returns = []
        self.change_holder = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'total_cost': self.total_cost,
            'paid_by': self.paid_by,
            'shared_among': self.shared_among,
            'personal_items': [item.to_dict() for item in self.personal_items],
            'change_returns': [cr.to_dict() for cr in self.change_returns],
            'change_holder': self.change_holder
        }
    
    @staticmethod
    def from_dict(data):
        expense = Expense(data['title'], data['total_cost'], data['id'])
        expense.paid_by = data.get('paid_by', [])
        expense.shared_among = data.get('shared_among', [])
        expense.personal_items = [PersonalItem.from_dict(item) for item in data.get('personal_items', [])]
        expense.change_returns = [ChangeReturn.from_dict(cr) for cr in data.get('change_returns', [])]
        expense.change_holder = data.get('change_holder')
        return expense


class Group:
    def __init__(self, name, mode="Over", group_id=None):
        self.id = group_id or str(uuid.uuid4())
        self.name = name
        self.mode = mode  # "Over" or "Exact"
        self.members = []
        self.expenses = []
    
    def add_member(self, member):
        self.members.append(member)
    
    def remove_member(self, member_id):
        self.members = [m for m in self.members if m.id != member_id]
    
    def add_expense(self, expense):
        self.expenses.append(expense)
    
    def get_member_by_id(self, member_id):
        for member in self.members:
            if member.id == member_id:
                return member
        return None
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'mode': self.mode,
            'members': [member.to_dict() for member in self.members],
            'expenses': [expense.to_dict() for expense in self.expenses]
        }
    
    @staticmethod
    def from_dict(data):
        group = Group(data['name'], data['mode'], data['id'])
        group.members = [Member.from_dict(m) for m in data.get('members', [])]
        group.expenses = [Expense.from_dict(e) for e in data.get('expenses', [])]
        return group


# ==================== DATA STORAGE ====================

class DataStore:
    def __init__(self, filename='kkb_data.json'):
        self.filename = filename
        self.groups = []
        self.load()
    
    def load(self):
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
                self.groups = [Group.from_dict(g) for g in data.get('groups', [])]
        except FileNotFoundError:
            self.groups = []
        except Exception as e:
            print(f"Error loading data: {e}")
            self.groups = []
    
    def save(self):
        try:
            data = {'groups': [g.to_dict() for g in self.groups]}
            with open(self.filename, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def add_group(self, group):
        self.groups.append(group)
        self.save()
    
    def remove_group(self, group_id):
        self.groups = [g for g in self.groups if g.id != group_id]
        self.save()
    
    def get_group_by_id(self, group_id):
        for group in self.groups:
            if group.id == group_id:
                return group
        return None


# ==================== CALCULATION ALGORITHMS ====================

class Calculator:
    @staticmethod
    def calculate_balances(group):
        balances = {}
        
        # Initialize balances
        for member in group.members:
            balances[member.id] = {
                'id': member.id,
                'name': member.name,
                'total_paid': 0.0,
                'total_owed': 0.0,
                'net_balance': 0.0,
                'holding_change': 0.0  # Track change being held
            }
        
        # Process each expense
        for expense in group.expenses:
            # Calculate personal items total
            personal_total = sum(item.item_cost for item in expense.personal_items)
            
            # Add personal item costs to owners
            for item in expense.personal_items:
                if item.member_id in balances:
                    balances[item.member_id]['total_owed'] += item.item_cost
            
            # Calculate shared cost
            shared_cost = expense.total_cost - personal_total
            
            # Distribute shared cost
            if expense.shared_among:
                share_per_person = shared_cost / len(expense.shared_among)
                for member_id in expense.shared_among:
                    if member_id in balances:
                        balances[member_id]['total_owed'] += share_per_person
            
            # Process payments
            total_paid = sum(payment['amount'] for payment in expense.paid_by)
            has_multiple_payers = len(expense.paid_by) > 1
            
            if group.mode == "Over":
                if has_multiple_payers:
                    # Track full payment amounts
                    for payment in expense.paid_by:
                        if payment['member_id'] in balances:
                            balances[payment['member_id']]['total_paid'] += payment['amount']
                    
                    # Track change being held
                    change = total_paid - expense.total_cost
                    if change > 0 and expense.change_holder:
                        returned_total = sum(cr.amount for cr in expense.change_returns)
                        remaining_change = change - returned_total
                        if remaining_change > 0.01:
                            balances[expense.change_holder]['holding_change'] += remaining_change
                    
                    # Adjust for change returns - only reduce receiver's paid amount
                    # The change holder is just returning excess money, not reducing their contribution
                    for change_return in expense.change_returns:
                        if change_return.to_member_id in balances:
                            balances[change_return.to_member_id]['total_paid'] -= change_return.amount
                else:
                    # Single payer: cap at expense cost
                    for payment in expense.paid_by:
                        if payment['member_id'] in balances:
                            capped_amount = min(payment['amount'], expense.total_cost)
                            balances[payment['member_id']]['total_paid'] += capped_amount
            
            elif group.mode == "Exact":
                # In exact mode, payments should already equal expense cost
                for payment in expense.paid_by:
                    if payment['member_id'] in balances:
                        balances[payment['member_id']]['total_paid'] += payment['amount']
        
        # Calculate net balance
        for member_id in balances:
            balances[member_id]['net_balance'] = (
                balances[member_id]['total_paid'] - balances[member_id]['total_owed']
            )
        
        return list(balances.values())
    
    @staticmethod
    def minimize_transactions(balances):
        settlements = []
        creditors = []
        debtors = []
        change_holders = []
        
        # First pass: identify change holders and calculate adjusted balances
        for member in balances:
            held_change = member.get('holding_change', 0.0)
            adjusted_balance = member['net_balance'] - held_change
            
            member_data = {
                'member': member,
                'remaining': adjusted_balance,
                'held_change': held_change,
                'original_balance': member['net_balance']
            }
            
            if held_change > 0.01:
                change_holders.append(member_data)
            
            if adjusted_balance > 0.01:
                creditors.append(member_data)
            elif adjusted_balance < -0.01:
                debtors.append(member_data)
        
        # Special handling: Change holders pay small creditors directly from held change
        for holder in change_holders:
            available_change = holder['held_change']
            
            # Find creditors (excluding the holder themselves) who can be paid from change
            other_creditors = [c for c in creditors if c['member']['id'] != holder['member']['id']]
            other_creditors.sort(key=lambda x: x['remaining'])  # Pay smaller amounts first
            
            for creditor in other_creditors[:]:  # Use slice to iterate over copy
                if available_change < 0.01:
                    break
                
                # Amount to pay is minimum of what creditor is owed and available change
                payment = min(creditor['remaining'], available_change)
                
                if payment > 0.01:
                    settlements.append({
                        'payer': holder['member']['name'],
                        'receiver': creditor['member']['name'],
                        'amount': round(payment, 2),
                        'is_from_change': True
                    })
                    
                    # Update remaining balances
                    available_change -= payment
                    creditor['remaining'] -= payment
                    holder['remaining'] += payment  # Holder's adjusted balance increases
                    
                    # Remove creditor if fully paid
                    if abs(creditor['remaining']) < 0.01:
                        creditors.remove(creditor)
        
        # Now run standard greedy algorithm for remaining balances
        creditors = [c for c in creditors if abs(c['remaining']) > 0.01]
        debtors = [d for d in debtors if abs(d['remaining']) > 0.01]
        
        creditors.sort(key=lambda x: x['remaining'], reverse=True)
        debtors.sort(key=lambda x: x['remaining'])
        
        creditor_idx = 0
        debtor_idx = 0
        
        while creditor_idx < len(creditors) and debtor_idx < len(debtors):
            creditor = creditors[creditor_idx]
            debtor = debtors[debtor_idx]
            
            payment = min(creditor['remaining'], abs(debtor['remaining']))
            
            settlements.append({
                'payer': debtor['member']['name'],
                'receiver': creditor['member']['name'],
                'amount': round(payment, 2),
                'is_from_change': False
            })
            
            creditor['remaining'] -= payment
            debtor['remaining'] += payment
            
            if abs(creditor['remaining']) < 0.01:
                creditor_idx += 1
            
            if abs(debtor['remaining']) < 0.01:
                debtor_idx += 1
        
        return settlements


# ==================== DIALOGS ====================

class CreateGroupDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Group")
        self.setModal(True)
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # Group name
        layout.addWidget(QLabel("Group Name:"))
        self.name_input = QLineEdit()
        layout.addWidget(self.name_input)
        
        # Mode selection
        layout.addWidget(QLabel("Mode:"))
        mode_layout = QVBoxLayout()
        
        self.over_radio = QRadioButton("Over (Allow overpayment & change tracking)")
        self.exact_radio = QRadioButton("Exact (Must pay exact amount only)")
        self.over_radio.setChecked(True)
        
        mode_layout.addWidget(self.over_radio)
        mode_layout.addWidget(self.exact_radio)
        layout.addLayout(mode_layout)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'name': self.name_input.text(),
            'mode': 'Over' if self.over_radio.isChecked() else 'Exact'
        }


class ImportMembersDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Import Members")
        self.setModal(True)
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Enter member names (one per line):"))
        self.text_edit = QTextEdit()
        layout.addWidget(self.text_edit)
        
        # File button
        file_btn = QPushButton("Load from File")
        file_btn.clicked.connect(self.load_from_file)
        layout.addWidget(file_btn)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def load_from_file(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Open File", "", "Text Files (*.txt);;All Files (*)")
        if filename:
            try:
                with open(filename, 'r') as f:
                    self.text_edit.setPlainText(f.read())
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not read file: {e}")
    
    def get_names(self):
        text = self.text_edit.toPlainText()
        names = [line.strip() for line in text.split('\n') if line.strip()]
        return names


class QRDisplayDialog(QDialog):
    def __init__(self, data, title="QR Code", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumSize(500, 600)

        layout = QVBoxLayout()

        # Instructions
        instruction = QLabel("Scan this QR code with your mobile app to import the group data:")
        instruction.setWordWrap(True)
        instruction.setFont(QFont("Arial", 11))
        layout.addWidget(instruction)

        # Generate QR code
        qr = qrcode.QRCode(version=None, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convert PIL image to QPixmap
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        qimage = QImage()
        qimage.loadFromData(buffer.getvalue())
        pixmap = QPixmap.fromImage(qimage)

        # Display QR code
        qr_label = QLabel()
        qr_label.setPixmap(pixmap.scaled(400, 400, Qt.KeepAspectRatio))
        qr_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(qr_label)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

        self.setLayout(layout)


class QRScannerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Scan QR Code")
        self.setModal(True)
        self.setMinimumSize(640, 520)

        self.scanned_data = None
        self.capture = None
        self.timer = QTimer()

        layout = QVBoxLayout()

        # Instructions
        instruction = QLabel("Position the QR code from mobile app in front of your camera:")
        instruction.setWordWrap(True)
        instruction.setFont(QFont("Arial", 11))
        layout.addWidget(instruction)

        # Video label
        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("border: 2px solid #ccc;")
        layout.addWidget(self.video_label)

        # Status label
        self.status_label = QLabel("Initializing camera...")
        self.status_label.setFont(QFont("Arial", 10))
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        # Buttons
        button_layout = QHBoxLayout()
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Start camera
        QTimer.singleShot(100, self.start_camera)

    def start_camera(self):
        try:
            self.capture = cv2.VideoCapture(0)
            if not self.capture.isOpened():
                self.status_label.setText("Error: Could not open camera")
                return

            self.timer.timeout.connect(self.update_frame)
            self.timer.start(30)
            self.status_label.setText("Scanning... Point camera at QR code")
        except Exception as e:
            self.status_label.setText(f"Camera error: {str(e)}")

    def update_frame(self):
        if self.capture is None:
            return

        ret, frame = self.capture.read()
        if not ret:
            return

        # Detect QR code using pyzbar
        # Restrict to only QR Codes to prevent misinterpretation of other barcode types
        decoded_objects = pyzbar.decode(frame, symbols=[pyzbar.ZBarSymbol.QRCODE])

        if decoded_objects:
            # Get data from the first QR code found
            data = decoded_objects[0].data.decode('utf-8')
            self.scanned_data = data
            self.status_label.setText("QR Code detected! Processing...")
            self.timer.stop()
            self.cleanup_camera()
            self.accept()
            return

        # Convert frame to QImage
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)

        # Display frame
        pixmap = QPixmap.fromImage(qt_image)
        self.video_label.setPixmap(pixmap.scaled(640, 480, Qt.KeepAspectRatio))

    def cleanup_camera(self):
        if self.capture:
            self.capture.release()
            self.capture = None

    def closeEvent(self, event):
        self.cleanup_camera()
        super().closeEvent(event)

    def reject(self):
        self.cleanup_camera()
        super().reject()

    def get_data(self):
        return self.scanned_data


# ==================== MAIN WINDOW ====================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KKB - Smart Expense Splitting System")
        self.setGeometry(100, 100, 1200, 800)
        
        self.data_store = DataStore()
        self.current_group = None
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        self.main_layout = QVBoxLayout(central_widget)
        
        # Create stacked views
        self.groups_list_widget = self.create_groups_list()
        self.group_view_widget = None
        
        self.main_layout.addWidget(self.groups_list_widget)
        
        self.show_groups_list()
    
    def create_groups_list(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Title
        title = QLabel("KKB - Smart Expense Splitting System")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Create group button
        create_btn = QPushButton("Create New Group")
        create_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; padding: 10px; font-size: 14px; }")
        create_btn.clicked.connect(self.create_group)
        layout.addWidget(create_btn)
        
        # Groups list
        self.groups_list = QListWidget()
        self.groups_list.itemDoubleClicked.connect(self.open_group)
        layout.addWidget(self.groups_list)
        
        self.refresh_groups_list()
        
        return widget
    
    def refresh_groups_list(self):
        self.groups_list.clear()
        for group in self.data_store.groups:
            item_text = f"{group.name} ({group.mode}) - {len(group.members)} members, {len(group.expenses)} expenses"
            self.groups_list.addItem(item_text)
    
    def create_group(self):
        dialog = CreateGroupDialog(self)
        if dialog.exec_():
            data = dialog.get_data()
            if data['name']:
                group = Group(data['name'], data['mode'])
                self.data_store.add_group(group)
                self.refresh_groups_list()
            else:
                QMessageBox.warning(self, "Error", "Please enter a group name")
    
    def open_group(self, item):
        index = self.groups_list.row(item)
        self.current_group = self.data_store.groups[index]
        self.show_group_view()
    
    def show_groups_list(self):
        if self.group_view_widget:
            self.group_view_widget.hide()
        self.groups_list_widget.show()
    
    def show_group_view(self):
        self.groups_list_widget.hide()
        
        if self.group_view_widget:
            self.main_layout.removeWidget(self.group_view_widget)
            self.group_view_widget.deleteLater()
        
        self.group_view_widget = self.create_group_view()
        self.main_layout.addWidget(self.group_view_widget)
        self.group_view_widget.show()
    
    def create_group_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Header
        header_layout = QHBoxLayout()
        back_btn = QPushButton("← Back to Groups")
        back_btn.clicked.connect(self.back_to_groups)
        header_layout.addWidget(back_btn)

        title = QLabel(f"{self.current_group.name} ({self.current_group.mode} Mode)")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        header_layout.addWidget(title)

        # QR Code buttons
        qr_show_btn = QPushButton("📱 Show QR Code")
        qr_show_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; padding: 5px; }")
        qr_show_btn.clicked.connect(self.show_group_qr)
        header_layout.addWidget(qr_show_btn)

        qr_scan_btn = QPushButton("📷 Scan QR Code")
        qr_scan_btn.setStyleSheet("QPushButton { background-color: #FF9800; color: white; padding: 5px; }")
        qr_scan_btn.clicked.connect(self.scan_expense_qr)
        header_layout.addWidget(qr_scan_btn)

        qr_upload_btn = QPushButton("📁 Upload QR Image")
        qr_upload_btn.setStyleSheet("QPushButton { background-color: #9C27B0; color: white; padding: 5px; }")
        qr_upload_btn.clicked.connect(self.upload_expense_qr)
        header_layout.addWidget(qr_upload_btn)

        delete_btn = QPushButton("Delete Group")
        delete_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        delete_btn.clicked.connect(self.delete_group)
        header_layout.addWidget(delete_btn)

        layout.addLayout(header_layout)
        
        # Tabs
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_members_tab(), "Members")
        self.tabs.addTab(self.create_add_expense_tab(), "Add Expense")
        self.tabs.addTab(self.create_breakdown_tab(), "Breakdown")
        self.tabs.addTab(self.create_summary_tab(), "Summary")
        
        layout.addWidget(self.tabs)
        
        return widget
    
    def refresh_current_tab(self):
        """Refresh the currently active tab"""
        if not self.tabs:
            return
            
        current_index = self.tabs.currentIndex()
        current_tab = self.tabs.widget(current_index)
        
        # Remove and recreate the tab
        self.tabs.removeTab(current_index)
        
        if current_index == 0:  # Members
            new_tab = self.create_members_tab()
        elif current_index == 1:  # Add Expense
            new_tab = self.create_add_expense_tab()
        elif current_index == 2:  # Breakdown
            new_tab = self.create_breakdown_tab()
        elif current_index == 3:  # Summary
            new_tab = self.create_summary_tab()
        
        self.tabs.insertTab(current_index, new_tab, current_tab.windowTitle())
        self.tabs.setCurrentIndex(current_index)
    
    def refresh_all_tabs(self):
        """Refresh all tabs"""
        tab_names = ["Members", "Add Expense", "Breakdown", "Summary"]
        current_index = self.tabs.currentIndex()
        
        # Clear all tabs
        while self.tabs.count() > 0:
            self.tabs.removeTab(0)
        
        # Recreate all tabs
        self.tabs.addTab(self.create_members_tab(), tab_names[0])
        self.tabs.addTab(self.create_add_expense_tab(), tab_names[1])
        self.tabs.addTab(self.create_breakdown_tab(), tab_names[2])
        self.tabs.addTab(self.create_summary_tab(), tab_names[3])
        
        # Restore the current tab
        self.tabs.setCurrentIndex(current_index)
    
    def create_members_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Import section
        import_group = QGroupBox("Import Members")
        import_layout = QVBoxLayout()
        
        import_btn = QPushButton("Import from Text/File")
        import_btn.clicked.connect(self.import_members)
        import_layout.addWidget(import_btn)
        
        import_group.setLayout(import_layout)
        layout.addWidget(import_group)
        
        # Manual add section
        add_group = QGroupBox("Add Member Manually")
        add_layout = QHBoxLayout()
        
        self.member_name_input = QLineEdit()
        self.member_name_input.setPlaceholderText("Member name")
        add_layout.addWidget(self.member_name_input)
        
        add_btn = QPushButton("Add Member")
        add_btn.clicked.connect(self.add_member)
        add_layout.addWidget(add_btn)
        
        add_group.setLayout(add_layout)
        layout.addWidget(add_group)
        
        # Members list
        self.members_list = QListWidget()
        layout.addWidget(QLabel("Current Members:"))
        layout.addWidget(self.members_list)
        
        # Remove button
        remove_btn = QPushButton("Remove Selected Member")
        remove_btn.clicked.connect(self.remove_member)
        layout.addWidget(remove_btn)
        
        self.refresh_members_list()
        
        return widget
    
    def refresh_members_list(self):
        self.members_list.clear()
        for member in self.current_group.members:
            self.members_list.addItem(member.name)
    
    def import_members(self):
        dialog = ImportMembersDialog(self)
        if dialog.exec_():
            names = dialog.get_names()
            for name in names:
                member = Member(name)
                self.current_group.add_member(member)
            self.data_store.save()
            self.refresh_all_tabs()
            QMessageBox.information(self, "Success", f"Imported {len(names)} members")
    
    def add_member(self):
        name = self.member_name_input.text().strip()
        if name:
            member = Member(name)
            self.current_group.add_member(member)
            self.data_store.save()
            self.member_name_input.clear()
            self.refresh_all_tabs()
        else:
            QMessageBox.warning(self, "Error", "Please enter a member name")
    
    def remove_member(self):
        current_item = self.members_list.currentRow()
        if current_item >= 0:
            reply = QMessageBox.question(self, "Confirm", "Remove this member?",
                                        QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                member = self.current_group.members[current_item]
                self.current_group.remove_member(member.id)
                self.data_store.save()
                self.refresh_all_tabs()
    
    def create_add_expense_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        if not self.current_group.members:
            layout.addWidget(QLabel("Please add members first!"))
            scroll.setWidget(widget)
            return scroll
        
        # Expense details
        details_group = QGroupBox("Expense Details")
        details_layout = QVBoxLayout()
        
        details_layout.addWidget(QLabel("Title:"))
        self.expense_title_input = QLineEdit()
        details_layout.addWidget(self.expense_title_input)
        
        details_layout.addWidget(QLabel("Total Cost:"))
        self.expense_cost_input = QDoubleSpinBox()
        self.expense_cost_input.setMaximum(999999)
        self.expense_cost_input.setPrefix("₱ ")
        self.expense_cost_input.setDecimals(2)
        details_layout.addWidget(self.expense_cost_input)
        
        details_group.setLayout(details_layout)
        layout.addWidget(details_group)
        
        # Who paid
        paid_group = QGroupBox("Who Paid?")
        paid_layout = QVBoxLayout()
        
        # In Exact mode, show remaining balance
        if self.current_group.mode == "Exact":
            self.remaining_label = QLabel("Remaining Balance: ₱0.00")
            self.remaining_label.setFont(QFont("Arial", 12, QFont.Bold))
            self.remaining_label.setStyleSheet("color: #2196F3;")
            paid_layout.addWidget(self.remaining_label)
        
        self.payer_widgets = []
        for member in self.current_group.members:
            h_layout = QHBoxLayout()
            checkbox = QCheckBox(member.name)
            checkbox.stateChanged.connect(self.update_change_holder)
            if self.current_group.mode == "Exact":
                checkbox.stateChanged.connect(self.update_remaining_balance)
            
            amount_input = QDoubleSpinBox()
            amount_input.setMaximum(999999)
            amount_input.setPrefix("₱ ")
            amount_input.setDecimals(2)
            amount_input.setEnabled(False)
            
            if self.current_group.mode == "Exact":
                amount_input.valueChanged.connect(self.update_remaining_balance)
            
            checkbox.stateChanged.connect(lambda state, inp=amount_input: inp.setEnabled(state == Qt.Checked))
            
            h_layout.addWidget(checkbox)
            h_layout.addWidget(amount_input)
            paid_layout.addLayout(h_layout)
            
            self.payer_widgets.append({'member_id': member.id, 'checkbox': checkbox, 'amount': amount_input})
        
        paid_group.setLayout(paid_layout)
        layout.addWidget(paid_group)
        
        # Change holder (for Over mode with multiple payers)
        self.change_holder_group = QGroupBox("Change Holder")
        ch_layout = QVBoxLayout()
        ch_layout.addWidget(QLabel("Who will hold the change?"))
        self.change_holder_combo = QComboBox()
        for member in self.current_group.members:
            self.change_holder_combo.addItem(member.name, member.id)
        ch_layout.addWidget(self.change_holder_combo)
        self.change_holder_group.setLayout(ch_layout)
        self.change_holder_group.hide()
        layout.addWidget(self.change_holder_group)
        
        # Split among
        split_group = QGroupBox("Split Among")
        split_layout = QVBoxLayout()
        
        self.split_widgets = []
        for member in self.current_group.members:
            checkbox = QCheckBox(member.name)
            checkbox.setChecked(True)
            split_layout.addWidget(checkbox)
            self.split_widgets.append({'member_id': member.id, 'checkbox': checkbox})
        
        split_group.setLayout(split_layout)
        layout.addWidget(split_group)
        
        # Personal items
        items_group = QGroupBox("Personal Items")
        items_layout = QVBoxLayout()
        
        item_form = QHBoxLayout()
        self.item_member_combo = QComboBox()
        for member in self.current_group.members:
            self.item_member_combo.addItem(member.name, member.id)
        item_form.addWidget(QLabel("Member:"))
        item_form.addWidget(self.item_member_combo)
        
        self.item_name_input = QLineEdit()
        self.item_name_input.setPlaceholderText("Item name")
        item_form.addWidget(self.item_name_input)
        
        self.item_cost_input = QDoubleSpinBox()
        self.item_cost_input.setMaximum(999999)
        self.item_cost_input.setPrefix("₱ ")
        self.item_cost_input.setDecimals(2)
        item_form.addWidget(self.item_cost_input)
        
        add_item_btn = QPushButton("Add Item")
        add_item_btn.clicked.connect(self.add_personal_item)
        item_form.addWidget(add_item_btn)
        
        items_layout.addLayout(item_form)
        
        self.personal_items_list = QListWidget()
        items_layout.addWidget(self.personal_items_list)
        
        remove_item_btn = QPushButton("Remove Selected Item")
        remove_item_btn.clicked.connect(self.remove_personal_item)
        items_layout.addWidget(remove_item_btn)
        
        items_group.setLayout(items_layout)
        layout.addWidget(items_group)
        
        # Submit button
        submit_btn = QPushButton("Add Expense")
        submit_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; padding: 10px; font-size: 14px; }")
        submit_btn.clicked.connect(self.add_expense)
        layout.addWidget(submit_btn)
        
        self.personal_items_data = []
        
        scroll.setWidget(widget)
        return scroll
    
    def update_remaining_balance(self):
        """Update remaining balance display for Exact mode"""
        if self.current_group.mode != "Exact":
            return
        
        total_cost = self.expense_cost_input.value()
        total_paid = 0.0
        
        for pw in self.payer_widgets:
            if pw['checkbox'].isChecked():
                total_paid += pw['amount'].value()
        
        remaining = total_cost - total_paid
        
        if remaining > 0.01:
            self.remaining_label.setText(f"Remaining Balance: ₱{remaining:.2f}")
            self.remaining_label.setStyleSheet("color: #2196F3;")
        elif remaining < -0.01:
            self.remaining_label.setText(f"OVERPAID by: ₱{abs(remaining):.2f}")
            self.remaining_label.setStyleSheet("color: #f44336;")
        else:
            self.remaining_label.setText("✓ Balance Matched!")
            self.remaining_label.setStyleSheet("color: #4CAF50;")
    
    def update_change_holder(self):
        if self.current_group.mode == "Over":
            checked_count = sum(1 for pw in self.payer_widgets if pw['checkbox'].isChecked())
            if checked_count > 1:
                self.change_holder_group.show()
            else:
                self.change_holder_group.hide()
    
    def add_personal_item(self):
        member_id = self.item_member_combo.currentData()
        item_name = self.item_name_input.text().strip()
        item_cost = self.item_cost_input.value()
        
        if item_name and item_cost > 0:
            member = self.current_group.get_member_by_id(member_id)
            item = PersonalItem(member_id, item_name, item_cost)
            self.personal_items_data.append(item)
            
            self.personal_items_list.addItem(f"{member.name}: {item_name} - ₱{item_cost:.2f}")
            self.item_name_input.clear()
            self.item_cost_input.setValue(0)
        else:
            QMessageBox.warning(self, "Error", "Please enter item name and cost")
    
    def remove_personal_item(self):
        current_row = self.personal_items_list.currentRow()
        if current_row >= 0:
            self.personal_items_data.pop(current_row)
            self.personal_items_list.takeItem(current_row)
    
    def add_expense(self):
        title = self.expense_title_input.text().strip()
        total_cost = self.expense_cost_input.value()
        
        if not title or total_cost <= 0:
            QMessageBox.warning(self, "Error", "Please enter title and cost")
            return
        
        # Get payers
        paid_by = []
        for pw in self.payer_widgets:
            if pw['checkbox'].isChecked():
                amount = pw['amount'].value()
                if amount > 0:
                    paid_by.append({'member_id': pw['member_id'], 'amount': amount})
        
        if not paid_by:
            QMessageBox.warning(self, "Error", "Please select at least one payer")
            return
        
        # Validate payments for Exact mode
        if self.current_group.mode == "Exact":
            total_paid = sum(p['amount'] for p in paid_by)
            if abs(total_paid - total_cost) > 0.01:
                QMessageBox.warning(self, "Error", 
                    f"In Exact mode, total paid (₱{total_paid:.2f}) must equal expense cost (₱{total_cost:.2f})")
                return
        
        # Get shared among
        shared_among = [sw['member_id'] for sw in self.split_widgets if sw['checkbox'].isChecked()]
        
        if not shared_among:
            QMessageBox.warning(self, "Error", "Please select at least one participant")
            return
        
        # Create expense
        expense = Expense(title, total_cost)
        expense.paid_by = paid_by
        expense.shared_among = shared_among
        expense.personal_items = self.personal_items_data.copy()
        
        # Set change holder if applicable
        if self.current_group.mode == "Over" and len(paid_by) > 1:
            expense.change_holder = self.change_holder_combo.currentData()
        
        self.current_group.add_expense(expense)
        self.data_store.save()
        
        QMessageBox.information(self, "Success", "Expense added successfully")
        
        # Clear form
        self.expense_title_input.clear()
        self.expense_cost_input.setValue(0)
        for pw in self.payer_widgets:
            pw['checkbox'].setChecked(False)
            pw['amount'].setValue(0)
        for sw in self.split_widgets:
            sw['checkbox'].setChecked(True)
        self.personal_items_data.clear()
        self.personal_items_list.clear()
        
        # Refresh tabs
        self.refresh_all_tabs()
    
    def create_breakdown_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        if not self.current_group.expenses:
            layout.addWidget(QLabel("No expenses added yet"))
            scroll.setWidget(widget)
            return scroll
        
        for expense in self.current_group.expenses:
            expense_frame = QFrame()
            expense_frame.setFrameStyle(QFrame.Box | QFrame.Raised)
            expense_layout = QVBoxLayout(expense_frame)
            
            # Title and cost
            title_label = QLabel(f"<b>{expense.title}</b> - ₱{expense.total_cost:.2f}")
            title_label.setFont(QFont("Arial", 12))
            expense_layout.addWidget(title_label)
            
            # Who paid
            expense_layout.addWidget(QLabel("<b>Who Paid:</b>"))
            total_paid = 0
            for payment in expense.paid_by:
                member = self.current_group.get_member_by_id(payment['member_id'])
                expense_layout.addWidget(QLabel(f"  {member.name}: ₱{payment['amount']:.2f}"))
                total_paid += payment['amount']
            expense_layout.addWidget(QLabel(f"<b>Total Paid: ₱{total_paid:.2f}</b>"))
            
            # Change tracking
            if self.current_group.mode == "Over" and len(expense.paid_by) > 1:
                change = total_paid - expense.total_cost
                if change > 0:
                    holder = self.current_group.get_member_by_id(expense.change_holder)
                    expense_layout.addWidget(QLabel(f"<b>Change: ₱{change:.2f}</b> held by {holder.name}"))
                    
                    # Show change returns
                    if expense.change_returns:
                        expense_layout.addWidget(QLabel("<b>Change Returns:</b>"))
                        for cr in expense.change_returns:
                            from_member = self.current_group.get_member_by_id(cr.from_member_id)
                            to_member = self.current_group.get_member_by_id(cr.to_member_id)
                            expense_layout.addWidget(QLabel(f"  {from_member.name} → {to_member.name}: ₱{cr.amount:.2f}"))
                    
                    # Change return form
                    returned_total = sum(cr.amount for cr in expense.change_returns)
                    remaining = change - returned_total
                    
                    if remaining > 0.01:
                        return_layout = QHBoxLayout()
                        return_layout.addWidget(QLabel("Return to:"))
                        
                        return_combo = QComboBox()
                        # Only show payers of this expense (excluding the change holder)
                        for payment in expense.paid_by:
                            if payment['member_id'] != expense.change_holder:
                                member = self.current_group.get_member_by_id(payment['member_id'])
                                if member:
                                    return_combo.addItem(member.name, member.id)
                        
                        # Validate that there are payers to return to
                        if return_combo.count() == 0:
                            expense_layout.addWidget(QLabel("<i>No other payers to return change to</i>"))
                        else:
                            return_layout.addWidget(return_combo)
                            
                            return_amount = QDoubleSpinBox()
                            return_amount.setMaximum(remaining)
                            return_amount.setValue(remaining)
                            return_amount.setPrefix("₱ ")
                            return_amount.setDecimals(2)
                            return_layout.addWidget(return_amount)
                            
                            return_btn = QPushButton("Return Change")
                            return_btn.clicked.connect(
                                lambda checked, e=expense, combo=return_combo, amt=return_amount: 
                                self.return_change(e, combo.currentData(), amt.value())
                            )
                            return_layout.addWidget(return_btn)
                            
                            expense_layout.addLayout(return_layout)
                    else:
                        expense_layout.addWidget(QLabel("<i>All change has been returned</i>"))
            
            # Personal items
            if expense.personal_items:
                expense_layout.addWidget(QLabel("<b>Personal Items:</b>"))
                for item in expense.personal_items:
                    member = self.current_group.get_member_by_id(item.member_id)
                    expense_layout.addWidget(QLabel(f"  {member.name}: {item.item_name} - ₱{item.item_cost:.2f}"))
            
            # Shared cost
            personal_total = sum(item.item_cost for item in expense.personal_items)
            shared_cost = expense.total_cost - personal_total
            expense_layout.addWidget(QLabel(f"<b>Shared Cost: ₱{shared_cost:.2f}</b>"))
            
            layout.addWidget(expense_frame)
        
        scroll.setWidget(widget)
        return scroll
    
    def return_change(self, expense, to_member_id, amount):
        if amount > 0:
            # Validate that the recipient is a payer of this expense
            is_payer = any(payment['member_id'] == to_member_id for payment in expense.paid_by)
            if not is_payer:
                QMessageBox.warning(self, "Error", "Change can only be returned to payers of this expense!")
                return
            
            change_return = ChangeReturn(expense.change_holder, to_member_id, amount)
            expense.change_returns.append(change_return)
            self.data_store.save()
            QMessageBox.information(self, "Success", "Change returned successfully")
            self.refresh_all_tabs()
    
    def create_summary_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        if not self.current_group.expenses:
            layout.addWidget(QLabel("No expenses to summarize yet"))
            scroll.setWidget(widget)
            return scroll
        
        # Calculate balances
        balances = Calculator.calculate_balances(self.current_group)
        settlements = Calculator.minimize_transactions(balances)
        
        # Balance table
        balance_group = QGroupBox("Member Balances")
        balance_layout = QVBoxLayout()
        
        balance_table = QTableWidget()
        
        # Add "Holding Change" column for Over mode
        if self.current_group.mode == "Over":
            balance_table.setColumnCount(5)
            balance_table.setHorizontalHeaderLabels(["Name", "Total Paid", "Total Owed", "Holding Change", "Net Balance"])
        else:
            balance_table.setColumnCount(4)
            balance_table.setHorizontalHeaderLabels(["Name", "Total Paid", "Total Owed", "Net Balance"])
        
        balance_table.setRowCount(len(balances))
        
        for i, member in enumerate(balances):
            balance_table.setItem(i, 0, QTableWidgetItem(member['name']))
            balance_table.setItem(i, 1, QTableWidgetItem(f"₱{member['total_paid']:.2f}"))
            balance_table.setItem(i, 2, QTableWidgetItem(f"₱{member['total_owed']:.2f}"))
            
            col_offset = 3
            if self.current_group.mode == "Over":
                holding = member.get('holding_change', 0.0)
                holding_item = QTableWidgetItem(f"₱{holding:.2f}")
                if holding > 0.01:
                    holding_item.setForeground(QColor(255, 140, 0))  # Orange
                balance_table.setItem(i, 3, holding_item)
                col_offset = 4
            
            net = member['net_balance']
            adjusted_net = net - member.get('holding_change', 0.0)
            
            if adjusted_net > 0.01:
                status = f"Gets back ₱{adjusted_net:.2f}"
                item = QTableWidgetItem(status)
                item.setForeground(QColor(0, 150, 0))
            elif adjusted_net < -0.01:
                status = f"Owes ₱{abs(adjusted_net):.2f}"
                item = QTableWidgetItem(status)
                item.setForeground(QColor(200, 0, 0))
            else:
                item = QTableWidgetItem("Even")
            
            balance_table.setItem(i, col_offset, item)
        
        balance_table.resizeColumnsToContents()
        balance_layout.addWidget(balance_table)
        balance_group.setLayout(balance_layout)
        layout.addWidget(balance_group)
        
        # Show change holdings summary for Over mode
        if self.current_group.mode == "Over":
            change_holders = [m for m in balances if m.get('holding_change', 0.0) > 0.01]
            if change_holders:
                change_group = QGroupBox("⚠️ Change Holdings")
                change_layout = QVBoxLayout()
                change_layout.addWidget(QLabel("<i>These members are holding change that needs to be returned:</i>"))
                for holder in change_holders:
                    label = QLabel(f"• {holder['name']}: ₱{holder['holding_change']:.2f}")
                    label.setStyleSheet("color: #FF8C00; font-weight: bold;")
                    change_layout.addWidget(label)
                change_group.setLayout(change_layout)
                layout.addWidget(change_group)
        
        # Settlements
        settlement_group = QGroupBox("Suggested Settlements")
        settlement_layout = QVBoxLayout()
        
        if not settlements:
            settlement_layout.addWidget(QLabel("✓ All Settled! Everyone is even."))
        else:
            # Separate change-based settlements from regular settlements
            change_settlements = [s for s in settlements if s.get('is_from_change', False)]
            regular_settlements = [s for s in settlements if not s.get('is_from_change', False)]
            
            if change_settlements:
                settlement_layout.addWidget(QLabel("<b>💵 From Held Change:</b>"))
                for settlement in change_settlements:
                    label = QLabel(f"➜ {settlement['payer']} → {settlement['receiver']}: ₱{settlement['amount']:.2f}")
                    label.setFont(QFont("Arial", 11))
                    label.setStyleSheet("color: #FF8C00;")
                    settlement_layout.addWidget(label)
                
                if regular_settlements:
                    settlement_layout.addWidget(QLabel(""))  # Spacer
            
            if regular_settlements:
                if change_settlements:
                    settlement_layout.addWidget(QLabel("<b>💳 Regular Payments:</b>"))
                for settlement in regular_settlements:
                    label = QLabel(f"➜ {settlement['payer']} → {settlement['receiver']}: ₱{settlement['amount']:.2f}")
                    label.setFont(QFont("Arial", 11))
                    settlement_layout.addWidget(label)
        
        settlement_group.setLayout(settlement_layout)
        layout.addWidget(settlement_group)
        
        # Expense summary
        summary_group = QGroupBox("Expense Summary")
        summary_layout = QVBoxLayout()
        
        for expense in self.current_group.expenses:
            summary_layout.addWidget(QLabel(f"• {expense.title}: ₱{expense.total_cost:.2f}"))
        
        total_expenses = sum(e.total_cost for e in self.current_group.expenses)
        summary_layout.addWidget(QLabel(f"<b>Total Expenses: ₱{total_expenses:.2f}</b>"))
        
        summary_group.setLayout(summary_layout)
        layout.addWidget(summary_group)
        
        scroll.setWidget(widget)
        return scroll
    
    def show_group_qr(self):
        """Generate and display QR code with group data"""
        if not self.current_group.members:
            QMessageBox.warning(self, "Error", "Please add members before generating QR code")
            return

        # Prepare group data for QR code
        group_data = {
            'type': 'group_setup',
            'group_id': self.current_group.id,
            'group_name': self.current_group.name,
            'mode': self.current_group.mode,
            'members': [{'id': m.id, 'name': m.name} for m in self.current_group.members]
        }

        # Convert to JSON string
        json_data = json.dumps(group_data)

        # Show QR dialog
        dialog = QRDisplayDialog(json_data, "Group Setup QR Code", self)
        dialog.exec_()

    def scan_expense_qr(self):
        """Scan QR code from mobile to import expense"""
        dialog = QRScannerDialog(self)
        if dialog.exec_():
            data = dialog.get_data()
            if data:
                try:
                    expense_data = json.loads(data)

                    # Validate data type
                    if expense_data.get('type') != 'expense':
                        QMessageBox.warning(self, "Error", "Invalid QR code: Not an expense QR code")
                        return

                    # Validate group ID
                    if expense_data.get('group_id') != self.current_group.id:
                        QMessageBox.warning(self, "Error", "This expense belongs to a different group")
                        return

                    # Create expense from scanned data
                    expense = Expense.from_dict(expense_data['expense'])

                    # Add to group
                    self.current_group.add_expense(expense)
                    self.data_store.save()

                    QMessageBox.information(self, "Success",
                                          f"Expense '{expense.title}' imported successfully!")
                    self.refresh_all_tabs()

                except json.JSONDecodeError:
                    QMessageBox.warning(self, "Error", "Invalid QR code data")
                except Exception as e:
                    QMessageBox.warning(self, "Error", f"Failed to import expense: {str(e)}")

    def upload_expense_qr(self):
        """Upload and decode QR code image from file to import expense"""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select QR Code Image",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp);;All Files (*)"
        )

        if not filename:
            return

        try:
            # Read the image using Pillow and decode with pyzbar
            img = Image.open(filename)
            # Restrict to only QR Codes to prevent misinterpretation of other barcode types
            decoded_objects = pyzbar.decode(img, symbols=[pyzbar.ZBarSymbol.QRCODE])

            if not decoded_objects:
                QMessageBox.warning(self, "Error", "No QR code found in the image")
                return

            # Get data from the first QR code found
            data = decoded_objects[0].data.decode('utf-8')

            # Parse the QR code data
            expense_data = json.loads(data)

            # Validate data type
            if expense_data.get('type') != 'expense':
                QMessageBox.warning(self, "Error", "Invalid QR code: Not an expense QR code")
                return

            # Validate group ID
            if expense_data.get('group_id') != self.current_group.id:
                QMessageBox.warning(self, "Error", "This expense belongs to a different group")
                return

            # Create expense from uploaded QR data
            expense = Expense.from_dict(expense_data['expense'])

            # Add to group
            self.current_group.add_expense(expense)
            self.data_store.save()

            QMessageBox.information(self, "Success",
                                  f"Expense '{expense.title}' imported successfully from image!")
            self.refresh_all_tabs()

        except json.JSONDecodeError:
            QMessageBox.warning(self, "Error", "Invalid QR code data")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to import expense: {str(e)}")

    def back_to_groups(self):
        self.current_group = None
        self.refresh_groups_list()
        self.show_groups_list()
    
    def delete_group(self):
        reply = QMessageBox.question(self, "Confirm", 
                                     f"Delete group '{self.current_group.name}'?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.data_store.remove_group(self.current_group.id)
            self.back_to_groups()


# ==================== MAIN ====================

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()