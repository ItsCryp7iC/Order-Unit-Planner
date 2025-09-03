import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import json
import os

# --- CALCULATION LOGIC (No changes here) ---

def solve_knapsack_down(target, items):
    if target <= 0 or not items: return 0, {}
    target_int = int(target * 100)
    items_int = {name: int(price * 100) for name, price in items.items()}
    item_names, item_prices = list(items_int.keys()), list(items_int.values())
    dp = [0] * (target_int + 1)
    item_selection = [""] * (target_int + 1)
    for i in range(1, target_int + 1):
        for j in range(len(item_prices)):
            if item_prices[j] <= i and dp[i - item_prices[j]] + item_prices[j] > dp[i]:
                dp[i] = dp[i - item_prices[j]] + item_prices[j]
                item_selection[i] = item_names[j]
    closest_value_int = max(dp)
    combination, remaining_value = {}, closest_value_int
    while remaining_value > 0:
        item_name = item_selection[remaining_value]
        if not item_name: break
        combination[item_name] = combination.get(item_name, 0) + 1
        remaining_value -= items_int[item_name]
    return closest_value_int / 100, combination

def solve_knapsack_up(target, items):
    if not items: return 0, {}
    solution_down, combo_down = solve_knapsack_down(target, items)
    if abs(solution_down - target) < 0.01:
        return solution_down, combo_down
    candidates = {}
    for name, price in items.items():
        new_total = solution_down + price
        new_combo = combo_down.copy()
        new_combo[name] = new_combo.get(name, 0) + 1
        if new_total not in candidates:
            candidates[new_total] = new_combo
    for item_to_remove, qty in combo_down.items():
        subtotal_after_removal = solution_down - items[item_to_remove]
        temp_combo = combo_down.copy()
        temp_combo[item_to_remove] -= 1
        if temp_combo[item_to_remove] == 0:
            del temp_combo[item_to_remove]
        needed = target - subtotal_after_removal
        best_item_to_add, min_price_over_needed = None, float('inf')
        for name, price in items.items():
            if price >= needed and price < min_price_over_needed:
                min_price_over_needed, best_item_to_add = price, name
        if best_item_to_add:
            swap_total = subtotal_after_removal + items[best_item_to_add]
            swap_combo = temp_combo.copy()
            swap_combo[best_item_to_add] = swap_combo.get(best_item_to_add, 0) + 1
            if swap_total not in candidates:
                candidates[swap_total] = swap_combo
    for name, price in items.items():
        if price >= target and price not in candidates:
            candidates[price] = {name: 1}
    if not candidates: return 0, {}
    best_up_total = min(candidates.keys())
    return best_up_total, candidates[best_up_total]

def find_balanced_combination(target, items):
    solutions = []
    for q in range(1, 10):
        cost_of_q_of_each = q * sum(items.values())
        if cost_of_q_of_each > target: break
        _, knapsack_combination = solve_knapsack_down(target - cost_of_q_of_each, items)
        final_combination = {name: q for name in items.keys()}
        for name, quantity in knapsack_combination.items():
            final_combination[name] += quantity
        quantities = list(final_combination.values())
        if not quantities: continue
        mean_qty = sum(quantities) / len(quantities)
        solutions.append({
            "total_value": sum(items[n] * q for n, q in final_combination.items()),
            "combination": final_combination,
            "balance_std_dev": sum((x - mean_qty) ** 2 for x in quantities) / len(quantities)
        })
    if not solutions: return 0, {}
    best_solution = min(solutions, key=lambda x: x['balance_std_dev'])
    return best_solution['total_value'], best_solution['combination']

# --- MAIN APPLICATION ---

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.products = []
        self.result_history = []
        self.history_index = -1
        self.product_file = "products.json"
        
        self.selection_price_labels = {}
        self.vat_var = ctk.StringVar()
        self.discount_var = ctk.StringVar()
        self.vat_var.trace_add("write", self.update_selection_list_prices)
        self.discount_var.trace_add("write", self.update_selection_list_prices)

        self.title("Order Unit Planner")
        self.geometry("800x850")
        ctk.set_appearance_mode("System")
        self.grid_columnconfigure(0, weight=3); self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)
        
        self.load_products()
        self.create_left_panel()
        self.create_right_panel()
        self.refresh_product_lists()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def load_products(self):
        if os.path.exists(self.product_file):
            try:
                with open(self.product_file, 'r') as f:
                    self.products = json.load(f)
            except json.JSONDecodeError:
                messagebox.showerror("Load Error", "Could not load products. The data file may be corrupt.")

    def save_products(self):
        with open(self.product_file, 'w') as f:
            json.dump(self.products, f, indent=4)

    def on_closing(self):
        self.save_products()
        self.destroy()

    def create_left_panel(self):
        left_frame = ctk.CTkFrame(self)
        left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # --- MODIFIED: Adjust row weights for resizing ---
        left_frame.grid_rowconfigure(5, weight=3) # Product selection list (more space)
        left_frame.grid_rowconfigure(7, weight=2) # Results frame (some space)
        left_frame.grid_columnconfigure(0, weight=1)

        self.create_target_frame(left_frame)
        self.create_adjustments_frame(left_frame)
        self.create_options_frame(left_frame)
        
        ctk.CTkLabel(left_frame, text="Select Products", font=ctk.CTkFont(weight="bold")).grid(row=3, column=0, padx=10, pady=(15, 0), sticky="w")
        select_header = ctk.CTkFrame(left_frame, fg_color="transparent")
        select_header.grid(row=4, column=0, padx=10, pady=(0, 5), sticky="ew")
        select_header.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(select_header, text="Product Name", font=ctk.CTkFont(slant="italic")).grid(row=0, column=1, padx=(35, 5), sticky="w")
        ctk.CTkLabel(select_header, text="Final Price", font=ctk.CTkFont(slant="italic"), width=60).grid(row=0, column=2, padx=5, sticky="w")

        self.selection_frame = ctk.CTkScrollableFrame(left_frame, label_text="")
        self.selection_frame.grid(row=5, column=0, padx=10, pady=0, sticky="nsew")
        self.selection_frame.grid_columnconfigure(1, weight=1)

        self.calculate_button = ctk.CTkButton(left_frame, text="Calculate", command=self.calculate)
        self.calculate_button.grid(row=6, column=0, padx=10, pady=10, sticky="ew")
        self.create_results_frame(left_frame)

    def create_right_panel(self):
        right_frame = ctk.CTkFrame(self)
        right_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        right_frame.grid_rowconfigure(2, weight=1); right_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right_frame, text="Manage Products", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        manage_header = ctk.CTkFrame(right_frame, fg_color="transparent")
        manage_header.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="ew")
        manage_header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(manage_header, text="Product Name", font=ctk.CTkFont(slant="italic")).grid(row=0, column=0, padx=5, sticky="w")
        ctk.CTkLabel(manage_header, text="Base Price", font=ctk.CTkFont(slant="italic"), width=60).grid(row=0, column=1, padx=5, sticky="w")
        
        self.product_list_frame = ctk.CTkScrollableFrame(right_frame, label_text="")
        self.product_list_frame.grid(row=2, column=0, padx=10, pady=0, sticky="nsew")
        self.product_list_frame.grid_columnconfigure(0, weight=1)
        self.create_add_product_frame(right_frame)

    def create_target_frame(self, parent):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        ctk.CTkLabel(frame, text="Target Value:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 5))
        self.target_entry = ctk.CTkEntry(frame, placeholder_text="e.g., 302.64")
        self.target_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
    
    def create_adjustments_frame(self, parent):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=1, column=0, padx=10, pady=0, sticky="ew")
        frame.grid_columnconfigure((1, 3), weight=1)
        ctk.CTkLabel(frame, text="VAT (%):", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=(10,2))
        self.vat_entry = ctk.CTkEntry(frame, placeholder_text="e.g., 17.40", textvariable=self.vat_var)
        self.vat_entry.grid(row=0, column=1, padx=(0,10), pady=10, sticky="ew")
        ctk.CTkLabel(frame, text="Discount (%):", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=(10,2))
        self.discount_entry = ctk.CTkEntry(frame, placeholder_text="e.g., 10", textvariable=self.discount_var)
        self.discount_entry.grid(row=0, column=3, padx=(0,10), pady=10, sticky="ew")

    def create_options_frame(self, parent):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.balanced_var = ctk.StringVar(value="off")
        ctk.CTkCheckBox(frame, text="Balanced Distribution", variable=self.balanced_var, onvalue="on", offvalue="off").grid(row=0, column=0, columnspan=2, padx=10, pady=5, sticky="w")
        self.include_all_var = ctk.StringVar(value="off")
        ctk.CTkCheckBox(frame, text="Include Each Once", variable=self.include_all_var, onvalue="on", offvalue="off").grid(row=0, column=2, columnspan=2, padx=10, pady=5, sticky="w")
        self.direction_var = ctk.StringVar(value="down")
        ctk.CTkLabel(frame, text="Closest Value:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkRadioButton(frame, text="Down", variable=self.direction_var, value="down").grid(row=1, column=1, padx=5, pady=5, sticky="w")
        ctk.CTkRadioButton(frame, text="Up", variable=self.direction_var, value="up").grid(row=1, column=2, padx=5, pady=5, sticky="w")

    def create_results_frame(self, parent):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=7, column=0, padx=10, pady=10, sticky="nsew")
        frame.grid_columnconfigure(0, weight=1) # Use column 0 instead of 1
        # --- MODIFIED: Add row weight for resizing ---
        frame.grid_rowconfigure(1, weight=1)
        
        title_frame = ctk.CTkFrame(frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, columnspan=3, padx=10, pady=(5,0), sticky="ew")
        title_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(title_frame, text="Results", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1)
        self.prev_button = ctk.CTkButton(title_frame, text="<", width=30, command=self.prev_result, state="disabled")
        self.prev_button.grid(row=0, column=0, sticky="w")
        self.next_button = ctk.CTkButton(title_frame, text=">", width=30, command=self.next_result, state="disabled")
        self.next_button.grid(row=0, column=2, sticky="e")
        
        self.results_textbox = ctk.CTkTextbox(frame, state="disabled")
        self.results_textbox.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

    def create_add_product_frame(self, parent):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=3, column=0, padx=10, pady=10, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        self.p_name = ctk.CTkEntry(frame, placeholder_text="Product Name")
        self.p_name.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        self.p_price = ctk.CTkEntry(frame, placeholder_text="Base Price")
        self.p_price.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        add_button = ctk.CTkButton(frame, text="Add Product", command=self.add_product)
        add_button.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
    
    def refresh_product_lists(self):
        for widget in self.product_list_frame.winfo_children(): widget.destroy()
        for widget in self.selection_frame.winfo_children(): widget.destroy()
        
        self.selection_vars, self.selection_price_labels = {}, {}
        sorted_products = sorted(self.products, key=lambda p: p['name'])

        for p in sorted_products:
            original_index = self.products.index(p)
            
            manage_frame = ctk.CTkFrame(self.product_list_frame)
            manage_frame.pack(fill="x", pady=(0, 3))
            manage_frame.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(manage_frame, text=p['name'], anchor="w").grid(row=0, column=0, padx=5, pady=2, sticky="ew")
            ctk.CTkLabel(manage_frame, text=f"{p['price']:.2f}", width=60, anchor="e").grid(row=0, column=1, padx=5, pady=2)
            ctk.CTkButton(manage_frame, text="Edit", width=50, command=lambda i=original_index: self.open_edit_dialog(i)).grid(row=0, column=2, padx=(5, 2), pady=3)
            ctk.CTkButton(manage_frame, text="X", width=25, fg_color="red", hover_color="darkred", command=lambda i=original_index: self.remove_product(i)).grid(row=0, column=3, padx=(0, 5), pady=3)
            
            select_frame = ctk.CTkFrame(self.selection_frame)
            select_frame.pack(fill="x", pady=(0, 3))
            select_frame.grid_columnconfigure(1, weight=1)
            self.selection_vars[p['name']] = ctk.StringVar(value="off")
            ctk.CTkCheckBox(select_frame, text="", variable=self.selection_vars[p['name']], onvalue="on", offvalue="off").grid(row=0, column=0, padx=5, pady=2)
            ctk.CTkLabel(select_frame, text=p['name'], anchor="w").grid(row=0, column=1, padx=5, pady=2, sticky="ew")
            price_label = ctk.CTkLabel(select_frame, text=f"{p['price']:.2f}", width=60, anchor="e")
            price_label.grid(row=0, column=2, padx=5, pady=2)
            self.selection_price_labels[p['name']] = price_label
        
        self.update_selection_list_prices()

    def update_selection_list_prices(self, *args):
        try:
            vat = float(self.vat_var.get() or 0)
            discount = float(self.discount_var.get() or 0)
        except (ValueError, TypeError): vat, discount = 0, 0
        
        for p_name, price_label in self.selection_price_labels.items():
            product_list = [p for p in self.products if p['name'] == p_name]
            if product_list:
                base_price = product_list[0]['price']
                final_price = base_price * (1 + (vat - discount) / 100)
                price_label.configure(text=f"{final_price:.2f}")

    def open_edit_dialog(self, index):
        product = self.products[index]
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Product"); dialog.geometry("300x180"); dialog.transient(self); dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(dialog, text="Product Name:").pack(padx=20, pady=(10, 0), anchor="w")
        name_entry = ctk.CTkEntry(dialog); name_entry.pack(fill="x", padx=20); name_entry.insert(0, product['name'])
        ctk.CTkLabel(dialog, text="Base Price:").pack(padx=20, pady=(10, 0), anchor="w")
        price_entry = ctk.CTkEntry(dialog); price_entry.pack(fill="x", padx=20); price_entry.insert(0, str(product['price']))
        ctk.CTkButton(dialog, text="Save Changes", command=lambda: self.update_product(index, name_entry.get(), price_entry.get(), dialog)).pack(pady=20, padx=20)

    def update_product(self, index, new_name, new_price_str, dialog):
        try: new_price = float(new_price_str)
        except (ValueError, TypeError): messagebox.showerror("Input Error", "Please enter a valid number for the price.", parent=dialog); return
        if not new_name: messagebox.showerror("Input Error", "Product name cannot be empty.", parent=dialog); return
        if any(i != index and p['name'] == new_name for i, p in enumerate(self.products)):
            messagebox.showerror("Input Error", f"A product named '{new_name}' already exists.", parent=dialog); return
        self.products[index] = {'name': new_name, 'price': new_price}
        self.refresh_product_lists()
        dialog.destroy()

    def add_product(self):
        name, price_str = self.p_name.get(), self.p_price.get()
        try: price = float(price_str)
        except (ValueError, TypeError): messagebox.showerror("Input Error", "Please enter a valid number for the price."); return
        if not name: messagebox.showerror("Input Error", "Product name cannot be empty."); return
        if any(p['name'] == name for p in self.products): messagebox.showerror("Input Error", f"A product named '{name}' already exists."); return
        self.products.append({'name': name, 'price': price})
        self.refresh_product_lists()
        self.p_name.delete(0, 'end'); self.p_price.delete(0, 'end')

    def remove_product(self, index):
        self.products.pop(index); self.refresh_product_lists()

    def calculate(self):
        try:
            target_final_value = float(self.target_entry.get())
            vat = float(self.vat_var.get() or 0)
            discount = float(self.discount_var.get() or 0)
        except (ValueError, TypeError): self.add_to_history("Error: Please enter valid numbers."); return
        
        selected_names = {name for name, var in self.selection_vars.items() if var.get() == 'on'}
        selected_info = [p for p in self.products if p['name'] in selected_names]
        
        if not selected_info: self.add_to_history("Error: Please select at least one product."); return

        items_to_calc = {p['name']: p['price'] for p in selected_info}
        
        adjustment_multiplier = 1 + (vat - discount) / 100
        if adjustment_multiplier < 0: self.add_to_history("Error: Invalid VAT/Discount combination."); return

        target_subtotal = target_final_value / adjustment_multiplier if adjustment_multiplier != 0 else float('inf')
        current_target, base_combination = target_subtotal, {}

        if self.include_all_var.get() == 'on':
            cost_of_all = sum(items_to_calc.values())
            if cost_of_all > current_target: self.add_to_history(f"Error: Base cost ({cost_of_all:.2f}) exceeds target subtotal ({current_target:.2f})."); return
            current_target -= cost_of_all
            base_combination = {name: 1 for name in items_to_calc.keys()}

        if self.balanced_var.get() == 'on':
            subtotal, combo = find_balanced_combination(current_target, items_to_calc)
        elif self.direction_var.get() == 'down':
            subtotal, combo = solve_knapsack_down(current_target, items_to_calc)
        else: # 'up'
            subtotal, combo = solve_knapsack_up(current_target, items_to_calc)

        for name, qty in base_combination.items(): combo[name] = combo.get(name, 0) + qty
        final_subtotal = sum(items_to_calc[name] * qty for name, qty in combo.items())
        final_total = final_subtotal * adjustment_multiplier
        self.format_and_store_result(target_final_value, final_total, final_subtotal, combo)

    def format_and_store_result(self, target, final, subtotal, combo):
        if not combo: result_str = "Could not find a valid combination."
        else:
            sorted_combo = sorted(combo.items(), key=lambda item: item[1], reverse=True)
            quantities_str = "\n".join([f"- {name}: {qty}" for name, qty in sorted_combo])
            result_str = (f"Target Value: {target:.2f}\n"
                          f"Achieved Final Value: {final:.2f}\n"
                          f" (Subtotal: {subtotal:.2f})\n"
                          f"-----------------------------------\n"
                          f"Required Quantities:\n"
                          f"{quantities_str}\n"
                          f"-----------------------------------\n"
                          f"Difference: {abs(target - final):.2f}")
        self.add_to_history(result_str)

    def add_to_history(self, result_str):
        self.result_history.append(result_str)
        self.history_index = len(self.result_history) - 1
        self.display_result()

    def display_result(self):
        if 0 <= self.history_index < len(self.result_history):
            text = self.result_history[self.history_index]
            self.results_textbox.configure(state="normal")
            self.results_textbox.delete("1.0", "end")
            self.results_textbox.insert("1.0", text)
            self.results_textbox.configure(state="disabled")
        self.prev_button.configure(state="normal" if self.history_index > 0 else "disabled")
        self.next_button.configure(state="normal" if self.history_index < len(self.result_history) - 1 else "disabled")

    def prev_result(self):
        if self.history_index > 0: self.history_index -= 1; self.display_result()
    
    def next_result(self):
        if self.history_index < len(self.result_history) - 1: self.history_index += 1; self.display_result()

if __name__ == "__main__":
    app = App()
    app.mainloop()