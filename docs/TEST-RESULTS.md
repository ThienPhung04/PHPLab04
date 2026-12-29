# Kiểm tra HTTP và giao dịch

| Kiểm tra | Expected | Actual | Kết quả |
|---|---|---|---|
| T01 upcoming six cards | 6 | 6 | PASS |
| T01 past event absent | False | False | PASS |
| T02 sport all filter | 2 | 2 | PASS |
| T03 unknown category safe | 6 | 6 | PASS |
| array query safe | 200 | 200 | PASS |
| literal injection finds zero | 0 | 0 | PASS |
| search location | True | True | PASS |
| paging retains params | True | True | PASS |
| T04 bad event abc | 404 | 404 | PASS |
| T04 bad event 999999 | 404 | 404 | PASS |
| T04 bad event -1 | 404 | 404 | PASS |
| T04 bad event 1%20OR%201=1 | 404 | 404 | PASS |
| T05 GET delete | 405 | 405 | PASS |
| T05 Allow | POST | POST | PASS |
| guest create login redirect | 303 | 303 | PASS |
| T16 XAMPP private config/config.php | True | True | PASS |
| T16 XAMPP private database/schema.sql | True | True | PASS |
| T16 XAMPP private app/models/Event.php | True | True | PASS |
| T16 XAMPP private .git/config | True | True | PASS |
| clubhub register | 303 | 303 | PASS |
| clubhub ignores posted role | user | user | PASS |
| clubhub hash stored | True | True | PASS |
| clubhub login | 303 | 303 | PASS |
| clubhub session rotated | True | True | PASS |
| clubhub register | 303 | 303 | PASS |
| clubhub ignores posted role | user | user | PASS |
| clubhub hash stored | True | True | PASS |
| clubhub login | 303 | 303 | PASS |
| clubhub session rotated | True | True | PASS |
| T06 student create 403 | 403 | 403 | PASS |
| T06 student attendees 403 | 403 | 403 | PASS |
| missing CSRF 403 | 403 | 403 | PASS |
| GET logout 405 | 405 | 405 | PASS |
| GET cancel 405 | 405 | 405 | PASS |
| clubhub login | 303 | 303 | PASS |
| clubhub session rotated | True | True | PASS |
| T07 invalid form 422 | 422 | 422 | PASS |
| T07 seven errors | 7 | 7 | PASS |
| T08 fake image rejected | 422 | 422 | PASS |
| oversize image rejected | 422 | 422 | PASS |
| create 303 | 303 | 303 | PASS |
| random upload filename | True | True | PASS |
| T09 early registration | 303 | 303 | PASS |
| T09 price_paid 80000 | 80000 | 80000 | PASS |
| owner from session | 12 | 12 | PASS |
| T11 duplicate no row | 1 | 1 | PASS |
| T13 other user cancel 403 | 403 | 403 | PASS |
| T10 early unavailable no insert | 0 | 0 | PASS |
| T10 unavailable message | True | True | PASS |
| T12 full/past 5 | 2 | 2 | PASS |
| T12 full/past 7 | 1 | 1 | PASS |
| T14 capacity below registered | 422 | 422 | PASS |
| T15 delete existing registrations 303 | 303 | 303 | PASS |
| T15 event remains | 1 | 1 | PASS |
| past edit blocked | 303 | 303 | PASS |
| update price | 303 | 303 | PASS |
| G02 snapshot unchanged | 80000 | 80000 | PASS |
| attendees revenue | True | True | PASS |
| my events own row | True | True | PASS |
| my events other hidden | False | False | PASS |
| owner cancellation | 303 | 303 | PASS |
| cancel removed | 0 | 0 | PASS |
| event remains after forged ticket | 303 | 303 | PASS |
| unknown ticket no insertion | 0 | 0 | PASS |
| past cancellation blocked redirect | 303 | 303 | PASS |
| past cancellation retains row | 1 | 1 | PASS |
| edit replacement image | 303 | 303 | PASS |
| new image different | True | True | PASS |
| old image deleted | False | False | PASS |
| new image present | True | True | PASS |
| delete unregistered event | 303 | 303 | PASS |
| deleted DB row | 0 | 0 | PASS |
| deleted photo cleaned | False | False | PASS |
| unknown registration 404 | 404 | 404 | PASS |
| concurrent last seat one success | 1 | 1 | PASS |
| concurrent one row | 1 | 1 | PASS |
| MiniShop hello | 200 | 200 | PASS |
| MiniShop hello/An | 200 | 200 | PASS |
| MiniShop abc | 404 | 404 | PASS |
| MiniShop products/999999 | 404 | 404 | PASS |
| MiniShop config/config.php | 404 | 404 | PASS |
| MiniShop POST hello 405 | 405 | 405 | PASS |
| MiniShop search mouse | 1 | 1 | PASS |
| minishop-mvc register | 303 | 303 | PASS |
| minishop-mvc ignores posted role | user | user | PASS |
| minishop-mvc hash stored | True | True | PASS |
| minishop-mvc login | 303 | 303 | PASS |
| minishop-mvc session rotated | True | True | PASS |
| MiniShop user create403 | 403 | 403 | PASS |
| minishop-mvc login | 303 | 303 | PASS |
| minishop-mvc session rotated | True | True | PASS |
| MiniShop fake image reject | 422 | 422 | PASS |
| MiniShop create | 303 | 303 | PASS |
| MiniShop distinct payment fees | True | True | PASS |
| MiniShop bad checkout422 | 422 | 422 | PASS |
| MiniShop order303 | 303 | 303 | PASS |
| MiniShop stock decremented | 2 | 2 | PASS |
| minishop-mvc register | 303 | 303 | PASS |
| minishop-mvc ignores posted role | user | user | PASS |
| minishop-mvc hash stored | True | True | PASS |
| minishop-mvc login | 303 | 303 | PASS |
| minishop-mvc session rotated | True | True | PASS |
| MiniShop other order403 | 403 | 403 | PASS |
| MiniShop updated price | 400000 | 400000 | PASS |
| MiniShop delete product | 303 | 303 | PASS |
| MiniShop deleted DB row | 0 | 0 | PASS |