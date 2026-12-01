import json

with open('library.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

#Книги читатели и выдачи
books = data['books']
readers = data['readers']
loans = data['loans']

books_by_id = {}
readers_by_id = {}

for book in books:
    books_by_id[book['id']] = book

for reader in readers:
    readers_by_id[reader['id']] = reader


print('Книг:', len(books))
print('Читателей:', len(readers))
print('Выдач:', len(loans))


reader_stats = {}

for reader in readers:
    reader_id = reader['id']

    reader_stats[reader_id] = {
        'name': reader['name'],
        'taken': 0,
        'returned': 0,
        'active': 0,
        'cost': 0,
        'expensive': '',
        'max_price': 0
    }

for loan in loans:
    reader_id = loan['reader_id']
    book = books_by_id[loan['book_id']]

    reader_stats[reader_id]['taken'] += 1

    if loan['status'] == 'returned':
        reader_stats[reader_id]['returned'] += 1

    if loan['status'] == 'active':
        reader_stats[reader_id]['active'] += 1
        reader_stats[reader_id]['cost'] += book['price']

        if book['price'] > reader_stats[reader_id]['max_price']:
            reader_stats[reader_id]['max_price'] = book['price']
            reader_stats[reader_id]['expensive'] = book['title']


top_readers = []

for reader_id in reader_stats:
    stats = reader_stats[reader_id]

    top_readers.append({
        'name': stats['name'],
        'active_books': stats['active'],
        'total_cost': stats['cost'],
        'most_expensive_book': stats['expensive'] if stats['expensive'] else None
    })

top_readers.sort(
    key=lambda x: (x['active_books'], x['total_cost']),
    reverse=True
)

top_readers = top_readers[:5]

print('\nТоп-5 читателей:')

for reader in top_readers:
    print(
        reader['name'],
        reader['active_books'], 'книг,',
        'стоимостью', reader['total_cost'], 'руб.,',
        'самая дорогая:', reader['most_expensive_book']
    )


debtors = []

print('\nЧитатели с невозвращёнными книгами:')

for reader_id in reader_stats:
    stats = reader_stats[reader_id]

    if stats['active'] > 0:
        print(
            stats['name'],
            '- взял', stats['taken'], 'книг,',
            'не вернул', stats['active']
        )

    debtors.append({
        'name': stats['name'],
        'books_taken': stats['taken'],
        'books_not_returned': stats['active'],
        'debt_amount': stats['cost']
    })




genres = set()
reader_genres = {}
genre_statistics = {}

for book in books:
    genre = book['genre']
    genres.add(genre)

    if genre not in genre_statistics:
        genre_statistics[genre] = {
            'book_count': 0,
            'total_value': 0,
            'popularity': 0
        }

    genre_statistics[genre]['book_count'] += 1
    genre_statistics[genre]['total_value'] += book['price']


for reader in readers:
    reader_genres[reader['id']] = set()

book_popularity = {}

for loan in loans:
    book = books_by_id[loan['book_id']]
    reader_id = loan['reader_id']
    genre = book['genre']
    book_id = book['id']

    genre_statistics[genre]['popularity'] += 1
    reader_genres[reader_id].add(genre)

    if book_id not in book_popularity:
        book_popularity[book_id] = 0

    book_popularity[book_id] += 1


print('\nЖанры библиотеки:')
print(genres)


common_genres = set()
first_reader = True

#перебираем читатеелй, для первого все жанры
#для остальных только пересечение
for reader_id in reader_genres:
    if first_reader:
        common_genres = reader_genres[reader_id].copy()
        first_reader = False
    else:
        common_genres = common_genres & reader_genres[reader_id]

print('\nЖанры, которые брали все читатели:')
print(common_genres)




print('\nЧитатели, которые брали книги каждого жанра:')

for reader_id in reader_genres:
    if reader_genres[reader_id] == genres:
        print(readers_by_id[reader_id]['name'])


print('\nСтатистика по жанрам:')

for genre in genre_statistics:
    stats = genre_statistics[genre]

    print(
        genre, ':',
        stats['book_count'], 'книг,',
        stats['total_value'], 'руб.,',
        'взяли', stats['popularity'], 'раз'
    )


popular_id = None #айди самой популярной
popular_count = 0 # максимальное число выдач

for book_id in book_popularity:
    if book_popularity[book_id] > popular_count:
        popular_count = book_popularity[book_id]
        popular_id = book_id

# проверка на пустоту
if popular_id is not None:
    popular_book = books_by_id[popular_id]

    print(
        '\nСамая популярная книга:',
        popular_book['title'],
        '-', popular_count, 'раз'
    )



summary = {
    'total_books': len(books),
    'total_readers': len(readers),
    'total_loans': len(loans),
    'active_loans': 0,
    'total_debt': 0
}

for reader_id in reader_stats:
    summary['active_loans'] += reader_stats[reader_id]['active']
    summary['total_debt'] += reader_stats[reader_id]['cost']


report = {
    'summary': summary,
    'top_readers': top_readers,
    'genre_statistics': genre_statistics,
    'debtors': debtors
}

with open('report.json', 'w', encoding='utf-8') as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

print('\nОтчёт сохранён в report.json')



count = 0
for loan in loans:
    if loan['status'] == 'returned':
        count += 1

print('Выдач со статусом returned:', count)