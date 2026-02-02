from flask import Flask, render_template, redirect, url_for, jsonify
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, URL
from flask_ckeditor import CKEditor, CKEditorField
from datetime import date



app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)
ckeditor = CKEditor(app)

# CREATE DATABASE
class Base(DeclarativeBase):
    pass
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///posts.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)



# CONFIGURE TABLE
class BlogPost(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    subtitle: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[str] = mapped_column(String(250), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    author: Mapped[str] = mapped_column(String(250), nullable=False)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)

    def to_dict(self):
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}

class CreatePostForm(FlaskForm):
    title = StringField(label="The blog post title", validators=[DataRequired()])
    subtitle = StringField("The subtitle", validators=[DataRequired()])
    date = StringField("Date", validators=[DataRequired()])
    author = StringField("The author's name", validators=[DataRequired()])
    img_url = StringField("A URL for the background image", validators=[DataRequired(),URL()])
    body = CKEditorField("Body content", validators=[DataRequired()])
    submit = SubmitField("Submit Post")



with app.app_context():
    db.create_all()


@app.route('/')
def get_all_posts():
    query_result = db.session.execute(db.select(BlogPost))
    all_posts=query_result.scalars().all()
    posts = []
    for post in all_posts:
        posts.append(BlogPost.to_dict(post))
    return render_template("index.html", all_posts=posts)


@app.route('/post/<post_id>')
def show_post(post_id):
    print(post_id)
    requested_post = BlogPost.query.get(post_id)
    return render_template("post.html", post=requested_post)



@app.route("/add", methods=["GET", "POST"])
def add_new_post(post_id=0):

    form=CreatePostForm()
    if form.validate_on_submit():
        new_post = BlogPost(
            title=form.title.data,
            subtitle=form.subtitle.data,
            date = form.date.data,
            body=form.body.data,
            author=form.author.data,
            img_url=form.img_url.data,
        )
        print(BlogPost.title)
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for("get_all_posts"))
    return render_template("make-post.html", form=form)



@app.route("/edit-post/<post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    post=BlogPost.query.get(post_id)
    edit_form = CreatePostForm(
        title=post.title,
        subtitle=post.subtitle,
        img_url=post.img_url,
        author=post.author,
        body=post.body,
        date=post.date
    )
    if edit_form.validate_on_submit():

        post.title=edit_form.title.data
        post.subtitle=edit_form.subtitle.data
        post.img_url=edit_form.img_url.data
        post.author = edit_form.author.data
        post.body = edit_form.body.data
        post.date = edit_form.date.data

        db.session.commit()
        return redirect(url_for("show_post", post_id = post.id))
    return render_template('make-post.html', form=edit_form, is_edit=True)


@app.route("/delete/<post_id>")
def delete_post(post_id):
    try:
        post_to_delete = db.session.execute(db.select(BlogPost).where(BlogPost.id==post_id)).scalar()
        db.session.delete(post_to_delete)
        db.session.commit()
        return jsonify(success="Post successfully deleted")
    except:
        return jsonify(error="Post not found"), 404

# Below is the code from previous lessons. No changes needed.
@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=True, port=5003)
