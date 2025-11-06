from django.shortcuts import render
from random import choice
from django.http import HttpResponseRedirect

from . import util


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def pages(request, title):
    content = util.get_entry(title)

    if content:
        return render(request, "encyclopedia/page.html", {
            "content": util.md2html(content),
            "title": title
        })
    
    return render(request, "encyclopedia/error.html", {
        "title": "Page not found",
        "message": """
                Uh oh we have a problem :(
                <br>
                You weren't meant to visit this page 'cause this cat ate it
            """,
        "code": 404
    })


def random(request):
    return HttpResponseRedirect(f"wiki/{choice(util.list_entries())}")


def search(request):
    query = request.GET['q'].lower()
    pages = util.list_entries()
    similar = list()

    for page in pages:
        pl = page.lower()
        if pl == query:
            return HttpResponseRedirect(f"wiki/{page}")
        elif query in pl:
            similar.append(page)
        
    return render(request, "encyclopedia/search.html", {
        "results": similar,
        "query": request.GET['q']
    })


def create(request):
    if request.method ==  "POST":
        title = request.POST['title'].lower()

        for page in util.list_entries():
            pl = page.lower()
            if pl == title:
                return render(request, "encyclopedia/error.html", {
                    "title": "Page already exists",
                    "message": """
                            Uh oh we have a problem :(
                            <br>
                            There's a conflict!
                            <br>
                            The page with this title is already under control by this cat
                        """,
                    "code": 409
                })
            
        util.save_entry(request.POST['title'], request.POST['markdown'].replace("\r", "") + "\n")
        return HttpResponseRedirect(f"wiki/{request.POST['title']}")     
        
    return render(request, "encyclopedia/create.html")


def edit(request, title):
    if request.method == "POST":
        util.save_entry(title, request.POST['markdown'].replace("\r", "").strip() + "\n")
        return HttpResponseRedirect(f"../{title}")
    
    return render(request, "encyclopedia/edit.html", {
        "markdown": util.get_entry(title),
        "title": title
    })