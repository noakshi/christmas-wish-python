Christmas Wish Tree - Full Python Website

1. Install Flask:
   pip install flask

2. Run the website:
   python app.py

3. Open in your browser:
   http://127.0.0.1:5000

Rules built in:
- Merry Christmas at the top, in a fancy Christmas font
- The Minecraft tree in front
- The 9 boxes in the Minecraft hotbar at the bottom of the tree
  are live. Choose your favourite box there, and that box
  hangs on the tree with your wish.
- Write a Wish below the tree
- Click a hanging box and the name and wish open right there
  by the box, on the tree, not in a panel below
- Only the browser that wrote a wish can edit that wish.
  Other people can open the box, but they get no Edit button,
  and the server also rejects their edit request.
  Wishes written before this rule have no owner browser saved,
  so nobody can edit those old wishes.
- Only the admin, the person handling the website, can delete
  messages. When you run python app.py, the terminal shows your
  secret admin delete link. Open it once in your browser, and
  after that only your browser sees the Delete Wish button on
  every wish. Do not share that link with anyone.
  Wish writers can edit their own wish, but they never see a
  Delete button, and the server also rejects delete requests
  from everyone except the admin.
  Deleting asks "Delete this wish forever?" first.
  Your admin key is saved in admin_key.txt on your computer.
  It is listed in .gitignore, so it never goes to GitHub.
- Santa Creeper peeks out from beside the tree every little
  while and says "Sss... Merry Christmas!" Click him for a
  confetti BOOM, a golden apple and an achievement.
  The wish boxes are never harmed.
- No song button: the song starts by itself on the first tap or
  click anywhere, then loops forever. Browsers block sound before
  the first interaction, so it cannot start before that.
- Falling snow and twinkling lights, so it feels alive
- English only
- GitHub ready: requirements.txt and .gitignore are included,
  so wishes.json stays on your computer and only code is pushed.

Wishes are saved in wishes.json.
Everyone who opens the same website can see and open all the boxes.
To make it live for everyone on the internet, deploy it online.
