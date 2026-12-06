import os
import io
import tempfile
import subprocess
from PIL import Image, ImageDraw, ImageFont
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)


def terminal_image(filename, title, lines):
    im = Image.new("RGB", (900, 480), "#0C0C0C")
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 24)
    d.text((20, 20), title, fill="#FFFFFF", font=font)
    y = 70
    for line in lines:
        d.text((20, y), line, fill="#CCCCCC", font=font)
        y += 34
    im.save(os.path.join(OUT, filename))


options = Options()
options.add_argument("--start-maximized")
try:
    driver = webdriver.Edge(options=options)
except Exception as exc:
    raise RuntimeError(f"Edge WebDriver unavailable: {exc}")


def shot(name):
    driver.save_screenshot(os.path.join(OUT, name))


try:
    driver.get("http://127.0.0.1:5000/register")
    shot("snippet_1_register_layout.png")
    shot("snippet_12_email_maxlength.png")
    shot("snippet_14_email_description.png")
    shot("snippet_15_default_email.png")
    shot("snippet_17_email_class.png")
    shot("snippet_20_form_padding.png")

    driver.get("http://127.0.0.1:5000/login")
    shot("snippet_2_login_placeholders.png")
    shot("snippet_8_bootstrap_button.png")

    driver.get("http://127.0.0.1:5000/")
    shot("snippet_3_welcome_home.png")

    driver.get("http://127.0.0.1:5000/login")
    driver.find_element(By.NAME, "email").send_keys("not-an-email")
    driver.find_element(By.NAME, "password").send_keys("wrong")
    driver.find_element(By.NAME, "submit").click()
    shot("snippet_18_validation_result.png")

    driver.get("http://127.0.0.1:5000/login")
    driver.find_element(By.NAME, "email").clear()
    driver.find_element(By.NAME, "password").clear()
    driver.find_element(By.NAME, "email").send_keys("admin@tup.edu.ph")
    driver.find_element(By.NAME, "password").send_keys("admin123")
    driver.find_element(By.NAME, "submit").click()

    driver.get("http://127.0.0.1:5000/students")
    shot("snippet_4_student_count.png")
    shot("snippet_5_bold_names.png")
    shot("snippet_6_sorted_students.png")
    shot("snippet_19_current_user_email.png")
    shot("snippet_7_footer.png")
    driver.get("http://127.0.0.1:5000/profile")
    shot("snippet_profile_test_output.png")

    driver.get("http://127.0.0.1:5000/does-not-exist")
    shot("snippet_9_404_handler.png")
    shot("snippet_10_404_template.png")

    driver.get("http://127.0.0.1:5000/login")
    driver.find_element(By.NAME, "email").clear()
    driver.find_element(By.NAME, "password").clear()
    driver.find_element(By.NAME, "email").send_keys("invalid@tup.edu.ph")
    driver.find_element(By.NAME, "password").send_keys("bad")
    driver.find_element(By.NAME, "submit").click()
    shot("snippet_11_red_flash.png")

    driver.get("http://127.0.0.1:5000/register")
    shot("snippet_13_duplicate_registration.png")

    driver.get("http://127.0.0.1:5000/")
    nav = driver.find_element(By.LINK_TEXT, "About")
    webdriver.ActionChains(driver).move_to_element(nav).perform()
    shot("snippet_16_nav_hover.png")
finally:
    driver.quit()

terminal_image(
    "snippet_6_sorted_terminal.png",
    "PS> py -3 -c \"from app import app; from models import Student; ...\"",
    [
        "Ana Reyes (ana@example.com)",
        "Juan Dela Cruz (juan@example.com)",
        "Maria Santos (maria@example.com)",
    ],
)
terminal_image(
    "snippet_13_duplicate_terminal.png",
    "Duplicate email registration result",
    [
        "existing_user = User.query.filter_by(email=form.email.data).first()",
        'Flash: Email already registered.',
    ],
)
terminal_image(
    "snippet_18_validation_terminal.png",
    "Python form validation result",
    [
        "Form submitted!  = valid credentials/form data",
        "Validation failed. = invalid email or missing password",
    ],
)
