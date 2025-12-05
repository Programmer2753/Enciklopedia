from flask import Flask, session, request, flash, render_template, redirect, url_for
from googletrans import Translator
from datetime import datetime
from collections import defaultdict
import os
import feedparser
from db_code import get_content, get_photo, get_user_by_id, get_user, add_user

authorized = False
registered = False

def start_site(site_id):
    session["site"] = site_id

def end_site():
    session.clear()

def gallery():
    return render_template("gallery.html")

def index():
    if request.method == "GET":
        start_site(-1)
        return main()
    else:
        site_id = request.form.get("site")
        start_site(site_id)
        return redirect(url_for("main"))
    
def authorization():
    global authorized
    if request.method == "POST":
        login_input = request.form["login"]
        password_input = request.form["password"]
        user = get_user(login_input, password_input)
        session['user'] = user
        if user and user[1] == login_input:
            authorized = True
            return redirect(url_for("main"))
        else:
            flash("Невірний логін або пароль", "error")
            return redirect(url_for("authorization"))

    return render_template("authorization.html")

def registration():
    global registered
    if request.method == "POST":
        login = request.form.get("login")
        name = request.form.get("name")
        password = request.form.get("password")
        confirm_password = request.form.get("confirmpassword")
        about = request.form.get("about")
        #user_photo = request.form.get("photo")

        if not login or not password:
            flash("Заповніть всі поля!", "error")
            return redirect(url_for("registration"))
        
        if password == confirm_password:
            user = request.form.copy()
            add_user(user)
            return redirect(url_for("authorization"))
        else:
            flash("Паролі не співпадають!", "error")
            return redirect(url_for("registration"))

        #print(f"Введено: {login_input=}, {password_input=}")
        #print(f"Знайдено в БД: {user=}")
        

    return render_template("registration.html")

def reset_password():
    return render_template("reset_pas.html")

def profile():
    global authorized
    if request.method == "POST":
        authorized = False
        session.clear()
        return redirect(url_for("main"))

    if not authorized:
        return redirect(url_for("authorization"))

    user = get_user_by_id(session['user'][0])
    #print(user)
    if not user:
        return "Користувача не знайдено"

    a = get_photo(session['user'][0])
    #with open(f"static/{session['user'][1]}.png", "wb") as file:
    #    file.write(a)

    #photo = (f"static/{session['user'][1]}.png") if (f"static/{session['user'][1]}.png") else url_for('static', filename='no_photo.png')
    if a and a[0]:
        filename = f"{session['user'][1]}.png"
        filepath = f"static/{filename}"
        with open(filepath, "wb") as file:
            file.write(a[0])
        photo = filepath
    else:
        photo = url_for('static', filename='no_photo.png')

    return render_template(
        "profile.html",
        us_login=user[0],
        us_name=user[1],
        us_about=user[2],
        us_photo=photo
    )

def privacy():
    return render_template("privacyterms.html")

#main pages

def events():
    feed = feedparser.parse("https://www.pravda.com.ua/rss/")

    grouped_news = defaultdict(lambda: defaultdict(list))

    for entry in feed.entries:
        published = datetime(*entry.published_parsed[:6])
        day = published.day
        month_name = published.strftime("%B")
        month_ukr = {
            "January": "Січень", "February": "Лютий", "March": "Березень", "April": "Квітень",
            "May": "Травень", "June": "Червень", "July": "Липень", "August": "Серпень",
            "September": "Вересень", "October": "Жовтень", "November": "Листопад", "December": "Грудень"
        }[month_name]

        date_label = f"{day} {month_ukr}"
        grouped_news[month_ukr][date_label].append({
            "title": entry.title,
            "link": entry.link
        })

    return render_template("events.html", grouped_news=grouped_news)

def edits():
    return render_template("edits.html")

def new_pages():
    return render_template("new_pages.html")

def random():
    return render_template("random.html")

def special():
    return render_template("special.html")

def community():
    return render_template("community.html")

def knaipa():
    return render_template("knaipa.html")

def media():
    return render_template("media.html")


#help
def help():
    return render_template("help.html")

def help_reg():
    return render_template("help_reg.html")

def help_navigation():
    return render_template("help_navigation.html")

def help_discution():
    return render_template("help_discution.html")

def help_search():
    return render_template("help_search.html")

def help_names():
    return render_template("help_names.html")



#secondary pages
def selected_articles():
    return render_template("selected_articles.html")

def archive():
    return render_template("archive.html")

def calendar():
    return render_template("calendar.html")

def good_articles():
    return render_template("good_articles.html")

def news():
    feed = feedparser.parse("https://www.pravda.com.ua/rss/")
    articles = feed["entries"][:5]  # перші 5 новин
    return render_template("news.html", articles=articles)

def main():
    images_by_date = {
        "06-24": {
            "title": "24 червня",
            "image": "img/06-24.jpg",
            "description": "Інтер’єр старої ратуші в Ґеттінґені, Німеччина."
        },
        "06-25": {
            "title": "25 червня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a6/Maritimes_Museum_Hamburg_%282024%29-L1005406.jpg/500px-Maritimes_Museum_Hamburg_%282024%29-L1005406.jpg",
            "description": "Колишній «Кайспейхер Б», Гамбург, Німеччина."
        },
        "06-26": {
            "title": "26 червня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0e/Gimbap_%28pixabay%29.jpg/500px-Gimbap_%28pixabay%29.jpg",
            "description": "Кімбап — корейська страва з рису, овочів і м’яса."
        },
        "06-27": {
            "title": "27 червня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/39/Vitral_em_Igreja_Santa_Efigenia.jpg/500px-Vitral_em_Igreja_Santa_Efigenia.jpg",
            "description": "Зображення Пресвятого Серця Ісуса в центрі вікна-троянди в базиліці «Пресвятого Таїнства» в Сан-Паулу, Бразилія. Сьогодні в Римсько-католицькій церкві свято Пресвятого Серця Господнього."
        },
        "06-28": {
            "title": "28 червня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/MG_PA_6_Race%2C_1300_cm%C2%B3%2C_Bj._1936_%282008-06-28_Sp%29.jpg/500px-MG_PA_6_Race%2C_1300_cm%C2%B3%2C_Bj._1936_%282008-06-28_Sp%29.jpg",
            "description": "Гоночний автомобіль на базі MG PA[en] з шестициліндровим двигуном об'ємом 1300 см³ в історичному паддоку Нюрбургрингу перед закритими боксами. Номерний знак змінено. Подія: «Фестиваль олдтаймерів» DAMC 05 2008."
        },
        "06-29": {
            "title": "29 червня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Lavant_St._Peter_und_Paul_Hochaltar_01.jpg/500px-Lavant_St._Peter_und_Paul_Hochaltar_01.jpg",
            "description": "Головний вівтар дочірньої церкви «Святих Петра і Павла» в Лаванті, Східний Тіроль, Австрія. У центрі триптиха зображено Святих Петра і Павла, що оточують Марію Помічницю християн. Сьогодні свято Святих Петра і Павла."
        },
        "06-30": {
            "title": "30 червня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c0/Strokkur%2C_%C3%81rea_geot%C3%A9rmica_de_Geysir%2C_Su%C3%B0urland%2C_Islandia%2C_2014-08-16%2C_DD_090.JPG/500px-Strokkur%2C_%C3%81rea_geot%C3%A9rmica_de_Geysir%2C_Su%C3%B0urland%2C_Islandia%2C_2014-08-16%2C_DD_090.JPG",
            "description": "Виверження гейзера Строккюр (ісландською: «збій»), у геотермальній зоні Хейкадалюр, в регіоні Судурланд, південно-західна Ісландія."
        },
        "07-01": {
            "title" "1 липня",
        },
        "07-02": {
            "title": "2 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6f/011_The_lion_king_Tryggve_in_the_Serengeti_National_Park_Photo_by_Giles_Laurent.jpg/500px-011_The_lion_king_Tryggve_in_the_Serengeti_National_Park_Photo_by_Giles_Laurent.jpg",
            "description": "Портрет дикого лева (Panthera leo) Трюггве, сина Сі-Боя, у Національному парку Серенгеті, Танзанія."
        },
        "07-03": {
            "title": "3 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Real_Monasterio_de_San_Juan_de_la_Pe%C3%B1a%2C_Huesca%2C_Espa%C3%B1a%2C_2023-01-05%2C_DD_48-50_HDR.jpg/500px-Real_Monasterio_de_San_Juan_de_la_Pe%C3%B1a%2C_Huesca%2C_Espa%C3%B1a%2C_2023-01-05%2C_DD_48-50_HDR.jpg",
            "description": ""
        },
        "07-04": {
            "title": "4 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7c/Princetown_%28AU%29%2C_Port_Campbell_National_Park%2C_Twelve_Apostles_--_2019_--_0930.jpg/500px-Princetown_%28AU%29%2C_Port_Campbell_National_Park%2C_Twelve_Apostles_--_2019_--_0930.jpg",
            "description": ""
        },
        "07-05": {
            "title": "5 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e2/Redstart_%28Phoenicurus_phoenicurus%29_male_ringed_Malta.jpg/500px-Redstart_%28Phoenicurus_phoenicurus%29_male_ringed_Malta.jpg",
            "description": ""
        },
        "07-06": {
            "title": "6 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/27/Rom_%28IT%29%2C_Br%C3%BCcke_%E2%80%9EPonte_Vittorio_Emanuele_II%E2%80%9C_--_2024_--_0732.jpg/500px-Rom_%28IT%29%2C_Br%C3%BCcke_%E2%80%9EPonte_Vittorio_Emanuele_II%E2%80%9C_--_2024_--_0732.jpg",
            "description": ""
        },
        "07-07": {
            "title": "7 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/76/Krakow-Collegium_Novum.jpg/500px-Krakow-Collegium_Novum.jpg",
            "description": ""
        },
        "07-08": {
            "title": "8 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1f/Breda_beeld_van_een_heilige_-_Sint-Antoniuskathedraal_2024-09-17.jpg/500px-Breda_beeld_van_een_heilige_-_Sint-Antoniuskathedraal_2024-09-17.jpg",
            "description": ""
        },
        "07-09": {
            "title": "9 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/ca/Rifling_of_a_cannon_%28M75%3B_90mm%3B_y.1891%3B_Austro-Hungarian%3B_exposed_in_Ljubljana%2C_Slovenia%29.jpg/500px-Rifling_of_a_cannon_%28M75%3B_90mm%3B_y.1891%3B_Austro-Hungarian%3B_exposed_in_Ljubljana%2C_Slovenia%29.jpg",
            "description": ""
        },
        "07-10": {
            "title": "10 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d2/Autor_nieznany%2C_%C5%9Bw._Anna_-_fragment_postaci._Malowid%C5%82o_%C5%9Bcienne.jpg/500px-Autor_nieznany%2C_%C5%9Bw._Anna_-_fragment_postaci._Malowid%C5%82o_%C5%9Bcienne.jpg",
            "description": ""
        },
        "07-11": {
            "title": "11 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Soba-Noodles-Deliveryman-Tokyo-1935.png/500px-Soba-Noodles-Deliveryman-Tokyo-1935.png",
            "description": ""
        },
        "07-12": {
            "title": "12 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Dragonblood_tree_in_Socotra_2.jpg/500px-Dragonblood_tree_in_Socotra_2.jpg",
            "description": ""
        },
        "07-13": {
            "title": "13 липня",
            "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5c/Zaaddozen_van_gewone_berenklauw_%28Heracleum_sphondylium%29._10-08-2023._%28actm.%29_02.jpg/500px-Zaaddozen_van_gewone_berenklauw_%28Heracleum_sphondylium%29._10-08-2023._%28actm.%29_02.jpg",
            "description": ""
        },
    }
    today_utc = datetime.utcnow()
    key = today_utc.strftime("%m-%d")

    # Отримуємо відповідні дані
    image_data = images_by_date.get(key, {
        "title": "Немає зображення",
        "image": "img/default.jpg",
        "description": "Сьогодні зображення не знайдено."
    })
 
    if authorized:
        user = get_user_by_id(session['user'][0])
        return render_template("main.html", us_login=user[0], data=image_data)
    
    return render_template("main.html", data=image_data)

def selected_lists():
    return render_template("selected_lists.html")

def about():
    return render_template("about.html")

def projects():
    return render_template("projects.html")

def how_to_use():
    return render_template("how_to_use.html")

def disclaimer():
    return render_template("disclaimer.html")

def welcome():
    return render_template("welcome.html")

def conduct():
    return render_template("conduct.html")

def developers():
    return render_template("developers.html")

def cookie():
    return render_template("cookie.html")

def feedback():
    return render_template("feedback.html")

def statistics():
    return render_template("statistics.html")

folder = os.getcwd()

app = Flask(__name__, template_folder="template", static_folder="static")
app.add_url_rule("/", "index", index, methods= ["post", "get"])
app.add_url_rule("/index", "index", index, methods= ["post", "get"])
app.add_url_rule("/authorization", "authorization", authorization, methods= ["post", "get"])
app.add_url_rule("/registration", "registration", registration, methods= ["post", "get"])
app.add_url_rule("/reset-password", "reset_pas", reset_password, methods= ["post", "get"])
app.add_url_rule("/profile", "profile", profile, methods= ["post", "get"])
app.add_url_rule("/privacy", "privacy", privacy, methods= ["post", "get"])

app.add_url_rule("/main", "main", main, methods= ["post", "get"])

app.add_url_rule("/events", "events", events, methods= ["post", "get"])
app.add_url_rule("/edits", "edits", edits, methods= ["post", "get"])
app.add_url_rule("/new-pages", "new-pages", new_pages, methods= ["post", "get"])
app.add_url_rule("/random", "random", random, methods= ["post", "get"])
app.add_url_rule("/special", "special", special, methods= ["post", "get"])
app.add_url_rule("/community", "community", community, methods= ["post", "get"])
app.add_url_rule("/knaipa", "knaipa", knaipa, methods= ["post", "get"])
app.add_url_rule("/help", "help", help, methods= ["post", "get"])
app.add_url_rule("/media", "media", media, methods= ["post", "get"])

app.add_url_rule("/selected-articles", "selected_articles", selected_articles, methods= ["post", "get"])
app.add_url_rule("/archive", "archive", archive, methods= ["post", "get"])
app.add_url_rule("/calendar", "calendar", calendar, methods= ["post", "get"])
app.add_url_rule("/gallery", "gallery", gallery, methods= ["post", "get"])
app.add_url_rule("/good-articles", "good_articles", good_articles, methods= ["post", "get"])
app.add_url_rule("/news", "news", news, methods= ["post", "get"])
app.add_url_rule("/selected-lists", "selected_lists", selected_lists, methods= ["post", "get"])
app.add_url_rule("/about", "about", about, methods= ["post", "get"])
app.add_url_rule("/projects", "projects", projects, methods= ["post", "get"])
app.add_url_rule("/how-to-use", "how_to_use", how_to_use, methods= ["post", "get"])
app.add_url_rule("/conduct", "conduct", conduct, methods= ["post", "get"])
app.add_url_rule("/developers", "developers", developers, methods= ["post", "get"])
app.add_url_rule("/cookie", "cookie", cookie, methods= ["post", "get"])
app.add_url_rule("/feedback", "feedback", feedback, methods= ["post", "get"])
app.add_url_rule("/statistics", "statistics", statistics, methods= ["post", "get"])

app.add_url_rule("/help:registration", "help_reg", help_reg, methods= ["post", "get"])
app.add_url_rule("/help:navigation", "help_navigation", help_navigation, methods= ["post", "get"])
app.add_url_rule("/help:discution", "help_discution", help_discution, methods= ["post", "get"])
app.add_url_rule("/help:search", "help_search", help_search, methods= ["post", "get"])
app.add_url_rule("/help:names", "help_names", help_names, methods= ["post", "get"])
app.add_url_rule("/disclaimer", "disclaimer", disclaimer, methods= ["post", "get"])
app.add_url_rule("/welcome", "welcome", welcome, methods= ["post", "get"])

app.config["SECRET_KEY"] = "gbasjmlfkajgmlfsfsaf"

if __name__ == "__main__":
    app.run()
