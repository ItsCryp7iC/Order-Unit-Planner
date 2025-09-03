# Order Unit Planner

A desktop utility to calculate the optimal quantity of products needed to reach a specific sales target value, with support for VAT, discounts, and advanced calculation modes.

Built with Python and CustomTkinter, this tool is designed for sales professionals, small business owners, and anyone who needs to build orders or invoices that meet precise financial targets. It uses the unbounded knapsack algorithm to find the most efficient combination of products.

## ✨ Features

  * **Target Value Calculation**: Input a target value and find the closest possible combination of products.
  * **Dynamic Product Management**:
      * Add, edit, and remove products with their base prices.
      * Your product list is automatically saved in a `products.json` file and reloaded on startup.
  * **Overall Adjustments**:
      * Apply a global VAT (%) and Discount (%) to the entire order.
  * **Live Price Updates**: The "Select Products" list dynamically updates item prices as you adjust VAT and discount values.
  * **Advanced Calculation Modes**:
      * **Closest Value Up/Down**: Choose whether to find a combination that is slightly less than or slightly more than the target.
      * **Balanced Distribution**: Find a combination that avoids a high quantity of any single product, ensuring a more even distribution.
      * **Include Each Once**: Force the calculation to include at least one of every selected product.
  * **Result History**: Navigate back and forth through previous calculation results using convenient `<` and `>` buttons.
  * **Modern UI**: A clean, two-panel interface built with CustomTkinter that is easy to navigate.

## 📸 Screenshots

Here is a look at the main interface of the Order Unit Planner.

<img width="800" height="882" alt="app-screenshot" src="https://github.com/user-attachments/assets/ed107011-604a-4db7-9c8e-e52fcd9417da" />

## 🚀 Installation & Usage

You can either run the script directly with Python or build the standalone executable.

### Running the Python Script

1.  **Prerequisites**: Make sure you have Python 3 installed.
2.  **Clone the repository**:
    ```
    git clone https://github.com/your-username/order-unit-planner.git
    cd order-unit-planner
    ```
3.  **Install dependencies**:
    ```
    pip install customtkinter
    ```
4.  **Run the application**:
    ```
    python order_planner_app.py
    ```

### Building the Executable (.exe)

1.  **Install PyInstaller**:
    ```
    pip install pyinstaller
    ```
2.  **Run the build command**:
    ```
    pyinstaller --onefile --windowed --name "Order Unit Planner" order_planner_app.py
    ```
3.  **Find your app**: The standalone executable will be located in the `dist` folder.

## 🛠️ Built With

  * **Python**: Core programming language.
  * **CustomTkinter**: For the modern graphical user interface.

## 🙏 Acknowledgements

  * This project was built entirely with the assistance of Google's **Gemini**. Its capabilities were instrumental in generating the code, debugging complex issues, implementing new features, and refining the logic from the initial concept to the final application.

## 📄 License

This project is licensed under the MIT License - see the `LICENSE` file for details.
