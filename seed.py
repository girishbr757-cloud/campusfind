from db import (
    clear_all_tables,
    count_deleted_stack,
    count_items,
    init_db,
    insert_claim,
    insert_item,
)


SEED_ITEMS = [
    ("Graphing Calculator FX-991EX", "Electronics", "Casio scientific calculator with sticker on lid", "Lecture Complex A", "2026-12-08", "lost", "open"),
    ("Graphing Calculator FX-991EX", "Electronics", "Found Casio FX-991EX left on podium", "Lecture Complex A", "2026-12-09", "found", "open"),
    ("Graphing Calculator FX-991EX", "Electronics", "Casio calculator in black hard cover", "Physics Block", "2026-12-04", "found", "open"),
    ("Matte Black Laptop Sleeve", "Bags & Backpacks", "14-inch padded zipper sleeve with stylus loop", "Central Library", "2026-12-11", "lost", "open"),
    ("Matte Black Laptop Sleeve", "Bags & Backpacks", "Found black 14-inch sleeve near printer desk", "Central Library", "2026-12-12", "found", "open"),
    ("Matte Black Laptop Sleeve", "Bags & Backpacks", "Black neoprene laptop sleeve with front pocket", "Innovation Hub", "2026-12-15", "found", "open"),
    ("Smart Campus ID Card", "Wallets & IDs", "Blue lanyard with smart ID badge", "Main Cafeteria", "2026-12-10", "lost", "open"),
    ("Smart Campus ID Card", "Wallets & IDs", "Found ID card on blue lanyard near coffee counter", "Main Cafeteria", "2026-12-10", "found", "open"),
    ("Brown Leather Wallet", "Wallets & IDs", "Tri-fold leather wallet with metro smartcard", "Gate 2 Bus Bay", "2026-12-13", "lost", "open"),
    ("Brown Leather Wallet", "Wallets & IDs", "Found brown leather wallet by shuttle bench", "Gate 2 Bus Bay", "2026-12-14", "found", "open"),
    ("Steel Flask 750ml", "Bottles & Gear", "Navy matte steel flask with carabiner cap", "Sports Complex", "2026-12-07", "lost", "open"),
    ("Steel Flask 750ml", "Bottles & Gear", "Found navy steel water flask on badminton court", "Sports Complex", "2026-12-08", "found", "open"),
    ("Steel Flask 750ml", "Bottles & Gear", "Silver 750ml insulated flask", "Track Pavilion", "2026-12-03", "found", "open"),
    ("Wireless Earbuds", "Electronics", "White charging case with left earbud inside", "Reading Room 2", "2026-12-17", "lost", "open"),
    ("Wireless Earbuds Case", "Electronics", "Found white earbuds case under corner desk", "Reading Room 2", "2026-12-18", "found", "open"),
    ("Library Locker Key #14", "Keys", "Small brass key with green plastic tag 14", "Central Library", "2026-12-12", "lost", "open"),
    ("Library Locker Key #14", "Keys", "Found brass key tagged 14 at circulation desk", "Central Library", "2026-12-12", "found", "open"),
    ("Cycle U-Lock Key", "Keys", "Black coated key on red spiral band", "West Bike Stand", "2026-12-16", "found", "open"),
    ("Hostel Key Ring", "Keys", "Two silver keys with brass keychain", "Emerald Hostel", "2026-12-09", "lost", "open"),
    ("65W GaN Charger", "Electronics", "Compact black USB-C adapter with orange cable", "CS Lab 3", "2026-12-19", "lost", "open"),
    ("65W GaN Charger", "Electronics", "Found black USB-C charger plugged into wall", "CS Lab 3", "2026-12-19", "found", "open"),
    ("Rose Gold Watch", "Accessories", "Minimalist wristwatch with mesh strap", "Auditorium", "2026-12-14", "lost", "open"),
    ("Rose Gold Watch", "Accessories", "Found mesh-strap watch backstage near row B", "Auditorium", "2026-12-15", "found", "open"),
    ("Foldable Grey Umbrella", "Accessories", "Windproof compact umbrella with strap", "Admin Courtyard", "2026-12-11", "lost", "open"),
    ("Foldable Grey Umbrella", "Accessories", "Found grey compact umbrella near fountain", "Admin Courtyard", "2026-12-11", "found", "open"),
    ("Prescription Glasses", "Accessories", "Round titanium frame glasses in tan case", "Lecture Complex B", "2026-12-18", "found", "open"),
    ("Polarized Aviators", "Accessories", "Dark sunglasses in zippered pouch", "Cricket Ground", "2026-12-06", "found", "open"),
    ("Canvas Messenger Bag", "Bags & Backpacks", "Olive green shoulder bag with sketch pad", "Design Studio", "2026-12-13", "lost", "open"),
    ("Canvas Messenger Bag", "Bags & Backpacks", "Found olive messenger bag on drafting table", "Design Studio", "2026-12-14", "found", "open"),
    ("Black Gym Duffel", "Bags & Backpacks", "Medium duffel containing skipping rope", "Sports Complex", "2026-12-10", "found", "open"),
    ("Algorithm Design Manual", "Books & Notes", "Paperback textbook with green highlighter marks", "CS Lab 1", "2026-12-15", "lost", "open"),
    ("Algorithm Design Manual", "Books & Notes", "Found algorithms paperback under terminal 12", "CS Lab 1", "2026-12-16", "found", "open"),
    ("Discrete Math Notebook", "Books & Notes", "Spiral notebook with graph paper pages", "Lecture Complex A", "2026-12-17", "found", "open"),
    ("Linear Algebra Workbook", "Books & Notes", "Blue ring binder with solved worksheets", "Math Block", "2026-12-12", "lost", "open"),
    ("Charcoal Pullover", "Clothing", "Dark charcoal sweatshirt size M", "Student Lounge", "2026-12-02", "found", "open"),
    ("Navy Windbreaker", "Clothing", "Light rain jacket with reflective cuff", "Track Pavilion", "2026-12-03", "found", "open"),
    ("Microbiology Lab Apron", "Clothing", "White cotton lab apron with pocket", "Biotech Wing", "2026-12-21", "lost", "open"),
    ("Bamboo Flute Bansuri", "Musical Instruments", "Concert C-scale bamboo flute in cloth sleeve", "Cultural Hall", "2026-12-20", "lost", "open"),
    ("Drafting Compass Set", "Stationery", "Metal precision compass box in blue tray", "Architecture Block", "2026-12-19", "lost", "open"),
    ("Highlighter Pouch", "Stationery", "Clear mesh pouch with pastel markers", "Central Library", "2026-12-09", "found", "open"),
    ("USB-C Hub 7-in-1", "Electronics", "Silver aluminum HDMI and SD card adapter", "Innovation Hub", "2026-12-20", "found", "open"),
    ("Bluetooth Presenter", "Electronics", "Black wireless slide clicker with USB receiver", "Seminar Hall 2", "2026-12-18", "found", "open"),
    ("Portable SSD 1TB", "Electronics", "Matte grey external SSD in rubber bumper", "Media Lab", "2026-12-22", "lost", "open"),
    ("Mechanical Pencil 0.5mm", "Stationery", "Knurled silver drafting pencil", "Architecture Block", "2026-12-16", "found", "open"),
    ("Badminton Racquet", "Bottles & Gear", "Carbon frame racquet in black shoulder cover", "Sports Complex", "2026-12-15", "lost", "open"),
    ("Cycling Gloves", "Bottles & Gear", "Black fingerless padded gloves", "West Bike Stand", "2026-12-14", "found", "open"),
    ("Green Knit Scarf", "Clothing", "Soft knitted forest green scarf", "Amphitheatre", "2026-12-11", "lost", "open"),
    ("Green Knit Scarf", "Clothing", "Found green knitted scarf on stone steps", "Amphitheatre", "2026-12-12", "found", "open"),
    ("HDMI Display Cable", "Electronics", "2-meter braided HDMI cable", "Seminar Hall 1", "2026-12-08", "found", "returned"),
    ("White Sports Cap", "Accessories", "Cotton baseball cap with university crest", "Cricket Ground", "2026-12-05", "found", "returned"),
    ("Zippered Coin Purse", "Wallets & IDs", "Small burgundy pouch with locker coins", "Main Cafeteria", "2026-12-19", "found", "open"),
    ("Kindle E-Reader", "Electronics", "Black e-reader in olive sleep cover", "Reading Room 1", "2026-12-21", "found", "open"),
    ("Stylus Pen White", "Electronics", "Magnetic tablet stylus with spare nib", "Design Studio", "2026-12-17", "lost", "open"),
    ("Stylus Pen White", "Electronics", "Found white tablet stylus on studio stool", "Design Studio", "2026-12-18", "found", "open"),
    ("Car Remote Key", "Keys", "Three-button black key fob with silver ring", "Visitor Parking", "2026-12-22", "found", "open"),
    ("Insulated Lunch Box", "Bottles & Gear", "Two-tier steel tiffin carrier in grey bag", "Main Cafeteria", "2026-12-20", "found", "open"),
    ("Acoustic Guitar Capo", "Accessories", "Black spring-loaded trigger capo", "Cultural Hall", "2026-12-15", "found", "open"),
    ("Red Umbrella", "Accessories", "Long-handle curved wooden stick umbrella", "Gate 1 Security", "2026-12-10", "found", "open"),
    ("Leather Belt Bag", "Bags & Backpacks", "Compact black waist pouch with zip pocket", "Student Lounge", "2026-12-23", "found", "open"),
    ("Laptop Stand Folding", "Electronics", "Silver aluminum folding desk riser", "Innovation Hub", "2026-12-21", "found", "open"),
]


SEED_CLAIMS = [
    (2, "Ananya Rao", "ananya.r@campus.edu", "Sticker of a blue planet under the Casio slide cover", "pending", "2026-12-24 09:10"),
    (2, "Vikram Joshi", "vikram.j@campus.edu", "Calculator has stored quadratic solver program from quiz 2", "pending", "2026-12-24 10:05"),
    (5, "Meera Nair", "meera.n@campus.edu", "Small silver pin attached to the front sleeve pocket", "pending", "2026-12-24 12:40"),
    (12, "Karthik Sen", "karthik.s@campus.edu", "Minor scratch near the bottom rim and black carabiner", "pending", "2026-12-25 16:15"),
]


def seed_database(db_path=None, force=False):
    init_db(db_path)
    if not force and (count_items(db_path) > 0 or count_deleted_stack(db_path) > 0):
        return False
    if force:
        clear_all_tables(db_path)
    created_items = []
    for entry in SEED_ITEMS:
        rec = insert_item(
            entry[0],
            entry[1],
            entry[2],
            entry[3],
            entry[4],
            entry[5],
            entry[6],
            db_path=db_path,
        )
        created_items.append(rec)
    for claim_entry in SEED_CLAIMS:
        idx = claim_entry[0] - 1
        target_item_id = created_items[idx].id if 0 <= idx < len(created_items) else claim_entry[0]
        insert_claim(
            target_item_id,
            claim_entry[1],
            claim_entry[2],
            claim_entry[3],
            claim_entry[4],
            claim_entry[5],
            db_path=db_path,
        )
    return True


if __name__ == "__main__":
    seeded = seed_database(force=True)
    print("Seeded CampusFind database:", seeded, "items:", count_items())
