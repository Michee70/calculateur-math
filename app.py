# -*- coding: utf-8 -*-
"""
Mathematical Calculator - Course Project
This program calculates derivative, integral and limit of a function
with step-by-step explanations for educational purposes.
"""

# Import web framework and templating
from flask import Flask, render_template, request

# Import math library for symbolic calculations
from sympy import *

# Import regular expressions for input validation
import re

# Initialize the web application
app = Flask(__name__)

# Declare 'x' as a math symbol
x = symbols('x')

# Translation dictionary for French, English and Russian
LANG = {
    'fr': {'title': '🎓 Calculateur Mathématique', 'prompt': 'Entrez une fonction de <b>x</b>...', 'button': 'Calculer', 'deriv': 'Dérivée', 'integ': 'Intégrale de 0 à 1', 'lim': 'LIMITE quand x → 0', 'new': '← Nouveau calcul', 'steps': 'Étapes de calcul', 'derivative_steps': 'Dérivée', 'integral_steps': 'Intégrale', 'limit_steps': 'Limite'},
    'en': {'title': '🎓 Mathematical Calculator', 'prompt': 'Enter a function of <b>x</b>...', 'button': 'Calculate', 'deriv': 'Derivative', 'integ': 'Integral from 0 to 1', 'lim': 'LIMIT as x → 0', 'new': '← New calculation', 'steps': 'Calculation steps', 'derivative_steps': 'Derivative', 'integral_steps': 'Integral', 'limit_steps': 'Limit'},
    'ru': {'title': '🎓 Математический калькулятор', 'prompt': 'Введите функцию от <b>x</b>...', 'button': 'Вычислить', 'deriv': 'Производная', 'integ': 'Интеграл от 0 до 1', 'lim': 'ПРЕДЕЛ при x → 0', 'new': '← Новый расчёт', 'steps': 'Этапы вычисления', 'derivative_steps': 'Производная', 'integral_steps': 'Интеграл', 'limit_steps': 'Предел'}
}

def safe_parse(expr_str):
    """Validate and convert user input into a safe math expression."""
    expr_str = expr_str.strip()
    if not expr_str:
        raise ValueError("Empty expression")
    
    # Check for dangerous characters (prevent code injection)
    dangerous = [';', ':', '!', '@', '$', '%', '^', '&', '=', '[', ']', '{', '}', '|', '\\', '"', "'", '<', '>', '?', '`', '\n', '\r']
    for char in dangerous:
        if char in expr_str:
            raise ValueError("Invalid characters detected")
    
    try:
        # Let SymPy validate the syntax
        expr = sympify(expr_str, evaluate=True)
        return expr
    except Exception as e:
        raise ValueError(f"Invalid syntax: {str(e)}")

def get_derivative_steps(expr):
    """Generate step-by-step explanations for derivative."""
    steps = []
    steps.append(f"**Function** : f(x) = {str(expr).replace('**', '^')}")
    
    # If it's a sum, apply sum rule
    if expr.is_Add:
        steps.append("**Rule applied** : derivative of sum = sum of derivatives")
        terms = expr.as_ordered_terms()
        for i, term in enumerate(terms, 1):
            d_term = diff(term, x)
            if term.is_constant():
                steps.append(f"  • Term {i} : {str(term)} → derivative = 0 (constant)")
            elif term.is_Pow and term.args[0] == x:
                steps.append(f"  • Term {i} : {str(term)} → power rule → {str(d_term).replace('**', '^')}")
            elif term.has(sin, cos, tan):
                steps.append(f"  • Term {i} : {str(term)} → standard derivative → {str(d_term).replace('**', '^')}")
            elif term.has(exp):
                steps.append(f"  • Term {i} : {str(term)} → exponential derivative → {str(d_term).replace('**', '^')}")
            elif term.has(log):
                steps.append(f"  • Term {i} : {str(term)} → logarithm derivative → {str(d_term).replace('**', '^')}")
            else:
                steps.append(f"  • Term {i} : {str(term)} → {str(d_term).replace('**', '^')}")
    else:
        # Simple expression (not a sum)
        d_expr = diff(expr, x)
        if expr.is_Pow and expr.args[0] == x:
            steps.append("**Power rule** : d/dx(x^n) = n·x^(n-1)")
        elif expr.has(sin):
            steps.append("**Standard derivative** : d/dx(sin(x)) = cos(x)")
        elif expr.has(cos):
            steps.append("**Standard derivative** : d/dx(cos(x)) = -sin(x)")
        elif expr.has(exp):
            steps.append("**Exponential derivative** : d/dx(e^x) = e^x")
        elif expr.has(log):
            steps.append("**Logarithm derivative** : d/dx(ln(x)) = 1/x")
        steps.append(f"**Result** : f'(x) = {str(d_expr).replace('**', '^')}")
    
    return steps

def get_integral_steps(expr):
    """Generate step-by-step explanations for integral."""
    steps = []
    steps.append(f"**Function to integrate** : f(x) = {str(expr).replace('**', '^')}")
    steps.append("**Interval** : from 0 to 1")
    
    if expr.is_Add:
        steps.append("**Rule** : integral of sum = sum of integrals")
        terms = expr.as_ordered_terms()
        for i, term in enumerate(terms, 1):
            int_term = integrate(term, (x, 0, 1))
            if term.is_constant():
                steps.append(f"  • Term {i} : ∫₀¹ {str(term)} dx = {str(int_term)}")
            elif term.is_Pow and term.args[0] == x:
                steps.append(f"  • Term {i} : ∫₀¹ {str(term)} dx → power rule → {str(int_term).replace('**', '^')}")
            elif term.has(sin, cos, exp):
                steps.append(f"  • Term {i} : ∫₀¹ {str(term)} dx → standard integral → {str(int_term).replace('**', '^')}")
            else:
                steps.append(f"  • Term {i} : ∫₀¹ {str(term)} dx = {str(int_term).replace('**', '^')}")
    else:
        int_expr = integrate(expr, (x, 0, 1))
        if expr.is_Pow and expr.args[0] == x:
            steps.append("**Power rule** : ∫x^n dx = x^(n+1)/(n+1)")
        elif expr.has(sin):
            steps.append("**Standard integral** : ∫sin(x) dx = -cos(x)")
        elif expr.has(cos):
            steps.append("**Standard integral** : ∫cos(x) dx = sin(x)")
        elif expr.has(exp):
            steps.append("**Exponential integral** : ∫e^x dx = e^x")
        steps.append(f"**Value on [0,1]** : ∫₀¹ f(x) dx = {str(int_expr).replace('**', '^')}")
    
    return steps

def get_limit_steps(expr):
    """Generate step-by-step explanations for limit."""
    steps = []
    steps.append(f"**Function** : f(x) = {str(expr).replace('**', '^')}")
    steps.append("**Study point** : x → 0")
    
    try:
        lim_val = limit(expr, x, 0)
        if lim_val.is_finite:
            steps.append("**Method** : direct substitution (function continuous at 0)")
            steps.append(f"**Result** : limₓ→₀ f(x) = {str(lim_val).replace('**', '^')}")
        elif lim_val == oo or lim_val == -oo:
            steps.append("**Behavior** : function tends to infinity")
            steps.append(f"**Result** : limₓ→₀ f(x) = {str(lim_val)}")
        else:
            steps.append(f"**Result after simplification** : limₓ→₀ f(x) = {str(lim_val).replace('**', '^')}")
    except:
        steps.append("**Warning** : undefined limit or complex indeterminate form")
    
    return steps

@app.route('/', methods=['GET', 'POST'])
def home():
    """Main page of the calculator. Shows form or results based on language."""
    # Get language from URL (default is French)
    lang = request.args.get('lang', 'fr')
    if lang not in LANG:
        lang = 'fr'
    tr = LANG[lang]
    
    if request.method == 'POST':
        user_input = request.form.get('func', '')
        try:
            # Parse and validate the expression
            expr = safe_parse(user_input)
            
            # Perform math calculations
            derivative = diff(expr, x)
            integral = integrate(expr, (x, 0, 1))
            limit_val = limit(expr, x, 0)
            
            # Generate step-by-step explanations
            steps_deriv = get_derivative_steps(expr)
            steps_integ = get_integral_steps(expr)
            steps_limit = get_limit_steps(expr)
            
            # Format for display (replace ** with ^)
            def fmt(e):
                return str(e).replace('**', '^')
            
            return render_template('result.html',
                                   input=user_input,
                                   original=fmt(expr),
                                   deriv=fmt(derivative),
                                   integ=fmt(integral),
                                   lim=fmt(limit_val),
                                   steps_deriv=steps_deriv,
                                   steps_integ=steps_integ,
                                   steps_limit=steps_limit,
                                   tr=tr,
                                   lang=lang)
                                   
        except Exception as e:
            # Handle errors
            error_msg = f"❌ {str(e)}"
            return render_template('index.html', 
                                   error=error_msg,
                                   last_input=user_input,
                                   tr=tr,
                                   lang=lang)
    
    # Show form (GET request)
    return render_template('index.html', tr=tr, lang=lang)

# Run the server (accessible from local network)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)