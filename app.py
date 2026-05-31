# -*- coding: utf-8 -*-
from flask import Flask, render_template, request
from sympy import *
import re

app = Flask(__name__)
x = symbols('x')

# Translation dictionary for French (fr), English (en), and Russian (ru)
LANG = {
    'fr': {'title': '🎓 Calculateur Mathématique', 'prompt': 'Entrez une fonction de <b>x</b>...', 'button': 'Calculer', 'deriv': 'Dérivée', 'integ': 'Intégrale de 0 à 1', 'lim': 'LIMITE quand x → 0', 'new': '← Nouveau calcul'},
    'en': {'title': '🎓 Mathematical Calculator', 'prompt': 'Enter a function of <b>x</b>...', 'button': 'Calculate', 'deriv': 'Derivative', 'integ': 'Integral from 0 to 1', 'lim': 'LIMIT as x → 0', 'new': '← New calculation'},
    'ru': {'title': '🎓 Математический калькулятор', 'prompt': 'Введите функцию от <b>x</b>...', 'button': 'Вычислить', 'deriv': 'Производная', 'integ': 'Интеграл от 0 до 1', 'lim': 'ПРЕДЕЛ при x → 0', 'new': '← Новый расчёт'}
}

def safe_parse(expr_str):
    """Validate and convert user input into a safe symbolic expression."""
    expr_str = expr_str.strip()
    if not expr_str:
        raise ValueError("Empty expression")
    # Allow only basic math characters and functions
    allowed = r'^[0-9+\-*/()x\s\*\*\.e]+(sin|cos|tan|log|exp|sqrt|pi)*$'
    if not re.match(allowed, expr_str.replace(' ', '')):
        raise ValueError("Invalid characters")
    return sympify(expr_str)

@app.route('/', methods=['GET', 'POST'])
def home():
    """Main page: shows input form or results in the selected language."""
    lang = request.args.get('lang', 'fr')
    if lang not in LANG:
        lang = 'fr'
    tr = LANG[lang]
    
    if request.method == 'POST':
        user_input = request.form.get('func', '')
        try:
            expr = safe_parse(user_input)
            derivative = diff(expr, x)
            integral = integrate(expr, (x, 0, 1))
            limit_val = limit(expr, x, 0)
            
            # Replace ** with ^ for better readability
            def fmt(e):
                return str(e).replace('**', '^')
            
            return render_template('result.html',
                                   input=user_input,
                                   deriv=fmt(derivative),
                                   integ=fmt(integral),
                                   lim=fmt(limit_val),
                                   tr=tr, lang=lang)
        except Exception as e:
            return render_template('index.html', error=str(e), last_input=user_input, tr=tr, lang=lang)
    
    return render_template('index.html', tr=tr, lang=lang)

# Run server (accessible from local network)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)