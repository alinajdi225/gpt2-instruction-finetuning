"""
Builds the instruction dataset `data/instruction_data.json` (Alpaca format:
{"instruction", "input", "output", "category"}).

How the data was curated
------------------------
The examples were written by an LLM assistant (Claude) following the curation
prompt below, the same workflow as asking ChatGPT for instruction/response
pairs. The LLM wrote the word lists, sentences, facts and answers; this script
only turns them into JSON records, mixes several phrasings of each
instruction, and *computes* the answers for numeric tasks (unit conversions,
arithmetic) so they are always correct.

Curation prompt (can be pasted into ChatGPT to regenerate or extend the data):

    You are helping me build an instruction-tuning dataset for a small GPT-2
    model. Produce examples in Alpaca format as JSON objects with the keys
    "instruction", "input" and "output". Cover these task families: antonyms,
    synonyms, past tense, plurals, active->passive voice, grammar correction,
    sentiment classification, capitals, unit conversion, simple arithmetic word
    problems, short definitions, English->Spanish/French translation, formal
    rewriting, one-sentence summaries, general-knowledge and science questions,
    categorisation, writing a sentence with a given word, rhymes, chemical
    symbols, and turning statements into questions. Keep outputs short (one or
    two sentences), factually correct, and phrased as complete sentences.
    Vary the wording of the instructions. Put the text to operate on in
    "input" when the task has one, otherwise leave "input" empty.
"""
import json
import random
from pathlib import Path

random.seed(123)
records = []


def add(cat, instruction, inp, output):
    records.append({"instruction": instruction, "input": inp, "output": output, "category": cat})


def pick(*templates):
    return random.choice(templates)


# 1. Antonyms -----------------------------------------------------------------
antonyms = [("hot", "cold"), ("happy", "sad"), ("fast", "slow"), ("strong", "weak"), ("rich", "poor"),
            ("early", "late"), ("open", "closed"), ("light", "dark"), ("young", "old"), ("hard", "soft"),
            ("full", "empty"), ("brave", "cowardly"), ("generous", "stingy"), ("ancient", "modern"),
            ("accept", "reject"), ("increase", "decrease"), ("victory", "defeat"), ("arrive", "depart"),
            ("expand", "contract"), ("noisy", "quiet"), ("smooth", "rough"), ("wide", "narrow"),
            ("deep", "shallow"), ("cheap", "expensive"), ("clean", "dirty"), ("wet", "dry"),
            ("polite", "rude"), ("heavy", "light"), ("simple", "complex"), ("true", "false"),
            ("friend", "enemy"), ("begin", "end"), ("buy", "sell"), ("remember", "forget"),
            ("optimistic", "pessimistic"), ("visible", "invisible"), ("include", "exclude"),
            ("maximum", "minimum"), ("innocent", "guilty"), ("temporary", "permanent"),
            ("success", "failure"), ("question", "answer"), ("above", "below"), ("public", "private"),
            ("sharp", "dull"), ("calm", "anxious"), ("ascend", "descend"), ("boring", "exciting")]
for w, a in antonyms:
    tmpl = pick("What is an antonym of '{w}'?", "Provide an antonym for the word '{w}'.",
                "Give the opposite of '{w}'.", "Find a word that means the opposite of '{w}'.")
    if random.random() < 0.5:
        add("antonym", tmpl.format(w=w), "", f"An antonym of '{w}' is '{a}'.")
    else:
        add("antonym", "Provide an antonym for the following word.", w, f"An antonym of '{w}' is '{a}'.")

# 2. Synonyms -----------------------------------------------------------------
synonyms = [("big", "large"), ("quick", "rapid"), ("smart", "intelligent"), ("begin", "start"),
            ("angry", "furious"), ("tired", "exhausted"), ("beautiful", "gorgeous"), ("difficult", "challenging"),
            ("help", "assist"), ("choose", "select"), ("funny", "humorous"), ("scared", "afraid"),
            ("small", "tiny"), ("buy", "purchase"), ("shout", "yell"), ("answer", "reply"),
            ("strange", "unusual"), ("ill", "sick"), ("wealthy", "rich"), ("gift", "present"),
            ("enormous", "huge"), ("simple", "easy"), ("silent", "quiet"), ("correct", "accurate"),
            ("journey", "trip"), ("brave", "courageous"), ("finish", "complete"), ("look", "glance"),
            ("damp", "moist"), ("famous", "renowned")]
for w, s in synonyms:
    tmpl = pick("What is a synonym of '{w}'?", "Give a synonym for '{w}'.",
                "Suggest a word with the same meaning as '{w}'.")
    add("synonym", tmpl.format(w=w), "", f"A synonym for '{w}' is '{s}'.")

# 3. Past tense ---------------------------------------------------------------
past = [("go", "went"), ("eat", "ate"), ("run", "ran"), ("write", "wrote"), ("swim", "swam"),
        ("think", "thought"), ("bring", "brought"), ("catch", "caught"), ("teach", "taught"),
        ("fly", "flew"), ("begin", "began"), ("sing", "sang"), ("drink", "drank"), ("choose", "chose"),
        ("forget", "forgot"), ("freeze", "froze"), ("speak", "spoke"), ("break", "broke"),
        ("drive", "drove"), ("ride", "rode"), ("throw", "threw"), ("grow", "grew"), ("draw", "drew"),
        ("buy", "bought"), ("seek", "sought"), ("walk", "walked"), ("play", "played"),
        ("study", "studied"), ("cry", "cried"), ("stop", "stopped")]
for v, p in past:
    tmpl = pick("What is the past tense of '{v}'?", "Convert the verb '{v}' to its past tense.",
                "Give the simple past form of '{v}'.")
    add("past_tense", tmpl.format(v=v), "", f"The past tense of '{v}' is '{p}'.")

# 4. Plurals ------------------------------------------------------------------
plurals = [("child", "children"), ("mouse", "mice"), ("goose", "geese"), ("tooth", "teeth"),
           ("foot", "feet"), ("woman", "women"), ("person", "people"), ("cactus", "cacti"),
           ("knife", "knives"), ("leaf", "leaves"), ("wolf", "wolves"), ("box", "boxes"),
           ("city", "cities"), ("baby", "babies"), ("potato", "potatoes"), ("hero", "heroes"),
           ("sheep", "sheep"), ("fish", "fish"), ("deer", "deer"), ("crisis", "crises"),
           ("analysis", "analyses"), ("phenomenon", "phenomena"), ("bus", "buses"),
           ("church", "churches"), ("ox", "oxen")]
for s, p in plurals:
    tmpl = pick("What is the plural form of '{s}'?", "Give the plural of '{s}'.",
                "Write the plural of the noun '{s}'.")
    add("plural", tmpl.format(s=s), "", f"The plural form of '{s}' is '{p}'.")

# 5. Passive voice ------------------------------------------------------------
passive = [
    ("The chef cooked the meal.", "The meal was cooked by the chef."),
    ("The cat chased the mouse.", "The mouse was chased by the cat."),
    ("The teacher graded the exams.", "The exams were graded by the teacher."),
    ("Shakespeare wrote Hamlet.", "Hamlet was written by Shakespeare."),
    ("The storm destroyed the bridge.", "The bridge was destroyed by the storm."),
    ("The children painted the fence.", "The fence was painted by the children."),
    ("The company hired three new engineers.", "Three new engineers were hired by the company."),
    ("The dog dug a hole in the garden.", "A hole was dug in the garden by the dog."),
    ("The committee approved the proposal.", "The proposal was approved by the committee."),
    ("My brother fixed the bicycle.", "The bicycle was fixed by my brother."),
    ("The wind knocked over the tree.", "The tree was knocked over by the wind."),
    ("The police arrested the thief.", "The thief was arrested by the police."),
    ("Maria baked a chocolate cake.", "A chocolate cake was baked by Maria."),
    ("The scientists discovered a new species.", "A new species was discovered by the scientists."),
    ("The mayor opened the new library.", "The new library was opened by the mayor."),
    ("The students cleaned the classroom.", "The classroom was cleaned by the students."),
    ("The artist painted a beautiful portrait.", "A beautiful portrait was painted by the artist."),
    ("Engineers built the dam in 1950.", "The dam was built by engineers in 1950."),
    ("The editor reviewed the article.", "The article was reviewed by the editor."),
    ("The gardener planted roses.", "Roses were planted by the gardener."),
    ("The mechanic repaired the engine.", "The engine was repaired by the mechanic."),
    ("The audience applauded the singer.", "The singer was applauded by the audience."),
    ("The kids ate all the cookies.", "All the cookies were eaten by the kids."),
    ("The manager signed the contract.", "The contract was signed by the manager."),
    ("A famous architect designed the museum.", "The museum was designed by a famous architect."),
    ("The farmer milks the cows every morning.", "The cows are milked by the farmer every morning."),
    ("The pilot landed the plane safely.", "The plane was landed safely by the pilot."),
    ("Lightning struck the old oak tree.", "The old oak tree was struck by lightning."),
    ("The jury reached a verdict.", "A verdict was reached by the jury."),
    ("The baby broke the vase.", "The vase was broken by the baby."),
]
for a, p in passive:
    add("passive_voice", pick("Rewrite the following sentence in passive voice.",
                              "Convert the sentence from active to passive voice.",
                              "Change this sentence to the passive voice."), a, p)

# 6. Grammar correction -------------------------------------------------------
grammar = [
    ("She don't like apples.", "She doesn't like apples."),
    ("They was going to the store.", "They were going to the store."),
    ("Me and him went to the park.", "He and I went to the park."),
    ("I has three brothers.", "I have three brothers."),
    ("The dogs is barking loudly.", "The dogs are barking loudly."),
    ("He go to school every day.", "He goes to school every day."),
    ("We was late for the meeting.", "We were late for the meeting."),
    ("Their going to the beach tomorrow.", "They're going to the beach tomorrow."),
    ("Its a beautiful day outside.", "It's a beautiful day outside."),
    ("She have finished her homework.", "She has finished her homework."),
    ("I seen that movie last week.", "I saw that movie last week."),
    ("There is many reasons to stay.", "There are many reasons to stay."),
    ("He runned to the bus stop.", "He ran to the bus stop."),
    ("The informations was useful.", "The information was useful."),
    ("Your the best friend I have.", "You're the best friend I have."),
    ("I didn't saw anything.", "I didn't see anything."),
    ("She is more taller than her sister.", "She is taller than her sister."),
    ("Each of the students have a book.", "Each of the students has a book."),
    ("I am agree with you.", "I agree with you."),
    ("He don't know nothing about it.", "He doesn't know anything about it."),
    ("The childrens are playing outside.", "The children are playing outside."),
    ("I goed to the market yesterday.", "I went to the market yesterday."),
    ("She can sings very well.", "She can sing very well."),
    ("We has a big garden.", "We have a big garden."),
    ("Who's book is this?", "Whose book is this?"),
    ("He is a honest man.", "He is an honest man."),
    ("I am living here since 2010.", "I have been living here since 2010."),
    ("Neither of them are coming.", "Neither of them is coming."),
    ("The team have won it's first match.", "The team has won its first match."),
    ("I want that you come with me.", "I want you to come with me."),
]
for wrong, right in grammar:
    add("grammar", pick("Correct the grammar in the following sentence.", "Fix the grammatical errors in this sentence.",
                        "Rewrite the sentence with correct grammar."), wrong, right)

# 7. Sentiment ----------------------------------------------------------------
sentiment = [
    ("I absolutely loved this movie, it was fantastic!", "positive"),
    ("The service was slow and the food was cold.", "negative"),
    ("The package arrived on Tuesday.", "neutral"),
    ("This is the best day of my life.", "positive"),
    ("I am so disappointed with this phone.", "negative"),
    ("The meeting is scheduled for 3 PM.", "neutral"),
    ("What a wonderful surprise, thank you so much!", "positive"),
    ("The hotel room was dirty and noisy.", "negative"),
    ("The store opens at nine in the morning.", "neutral"),
    ("Our new puppy makes us smile every day.", "positive"),
    ("I regret buying this laptop.", "negative"),
    ("The train departs from platform four.", "neutral"),
    ("The concert was amazing and the crowd was full of energy.", "positive"),
    ("My order was wrong for the third time.", "negative"),
    ("The report contains ten pages.", "neutral"),
    ("I'm thrilled with the results of the project.", "positive"),
    ("This book was boring and far too long.", "negative"),
    ("Water boils at 100 degrees Celsius at sea level.", "neutral"),
    ("The staff were friendly and very helpful.", "positive"),
    ("The software keeps crashing and nobody helps.", "negative"),
    ("She moved to Berlin last year.", "neutral"),
    ("I can't wait to visit again, it was perfect.", "positive"),
    ("The traffic this morning was terrible.", "negative"),
    ("The museum has three floors.", "neutral"),
    ("This recipe turned out delicious.", "positive"),
    ("The battery dies after an hour, which is awful.", "negative"),
    ("The bus usually comes every fifteen minutes.", "neutral"),
    ("Everyone at the party had a great time.", "positive"),
    ("I waited two hours and the doctor never came.", "negative"),
    ("The library is next to the post office.", "neutral"),
    ("I'm proud of how much my students have improved.", "positive"),
    ("The movie's ending was a complete letdown.", "negative"),
    ("The meeting room has a projector.", "neutral"),
    ("These shoes are incredibly comfortable.", "positive"),
    ("The customer support was rude and unhelpful.", "negative"),
    ("The class starts at eight o'clock.", "neutral"),
    ("The view from the mountain was breathtaking.", "positive"),
    ("I hate waiting in long lines.", "negative"),
    ("Tomatoes are usually red when ripe.", "neutral"),
    ("Thank you for the lovely dinner, it was perfect.", "positive"),
]
for text, lab in sentiment:
    add("sentiment", pick("Classify the sentiment of the following sentence as positive, negative, or neutral.",
                          "Is the sentiment of this text positive, negative, or neutral?",
                          "Determine whether the following review is positive, negative, or neutral."),
        text, f"The sentiment is {lab}.")

# 8. Capitals -----------------------------------------------------------------
capitals = [("France", "Paris"), ("Germany", "Berlin"), ("Italy", "Rome"), ("Spain", "Madrid"),
            ("Japan", "Tokyo"), ("Canada", "Ottawa"), ("Australia", "Canberra"), ("Brazil", "Brasília"),
            ("Egypt", "Cairo"), ("Kenya", "Nairobi"), ("India", "New Delhi"), ("China", "Beijing"),
            ("Russia", "Moscow"), ("Mexico", "Mexico City"), ("Argentina", "Buenos Aires"),
            ("Lebanon", "Beirut"), ("Turkey", "Ankara"), ("Greece", "Athens"), ("Portugal", "Lisbon"),
            ("Norway", "Oslo"), ("Sweden", "Stockholm"), ("Finland", "Helsinki"), ("Poland", "Warsaw"),
            ("Ireland", "Dublin"), ("South Korea", "Seoul"), ("Thailand", "Bangkok"),
            ("Vietnam", "Hanoi"), ("Peru", "Lima"), ("Chile", "Santiago"), ("Nigeria", "Abuja"),
            ("Morocco", "Rabat"), ("Saudi Arabia", "Riyadh"), ("Iran", "Tehran"), ("Austria", "Vienna"),
            ("Switzerland", "Bern"), ("Netherlands", "Amsterdam"), ("Belgium", "Brussels"),
            ("Denmark", "Copenhagen"), ("Hungary", "Budapest"), ("New Zealand", "Wellington")]
for c, cap in capitals:
    tmpl = pick("What is the capital of {c}?", "Name the capital city of {c}.", "Which city is the capital of {c}?")
    add("capital", tmpl.format(c=c), "", f"The capital of {c} is {cap}.")


# 9. Unit conversions (answers computed) -------------------------------------
def fmt(x):
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


for km in [2, 5, 7, 12, 3.5, 0.8]:
    add("unit_conversion", pick(f"Convert {fmt(km)} kilometers to meters.", f"How many meters are in {fmt(km)} kilometers?"),
        "", f"{fmt(km)} kilometers is {fmt(km * 1000)} meters.")
for kg in [3, 8, 1.5, 0.25, 10]:
    add("unit_conversion", pick(f"Convert {fmt(kg)} kilograms to grams.", f"How many grams are in {fmt(kg)} kilograms?"),
        "", f"{fmt(kg)} kilograms is {fmt(kg * 1000)} grams.")
for h in [2, 5, 1.5, 3, 24]:
    add("unit_conversion", pick(f"Convert {fmt(h)} hours to minutes.", f"How many minutes are in {fmt(h)} hours?"),
        "", f"{fmt(h)} hours is {fmt(h * 60)} minutes.")
for c in [0, 10, 20, 25, 30, 35, 40, 100, -10, 15]:
    f = c * 9 / 5 + 32
    add("unit_conversion", pick(f"Convert {c} degrees Celsius to Fahrenheit.", f"What is {c}°C in Fahrenheit?"),
        "", f"{c} degrees Celsius is {fmt(f)} degrees Fahrenheit.")
for cm in [150, 250, 75, 1000]:
    add("unit_conversion", pick(f"Convert {cm} centimeters to meters.", f"How many meters is {cm} centimeters?"),
        "", f"{cm} centimeters is {fmt(cm / 100)} meters.")
for l in [2, 4.5, 0.5, 6]:
    add("unit_conversion", pick(f"Convert {fmt(l)} liters to milliliters.", f"How many milliliters are in {fmt(l)} liters?"),
        "", f"{fmt(l)} liters is {fmt(l * 1000)} milliliters.")
for m in [120, 300, 90, 45]:
    add("unit_conversion", pick(f"Convert {m} minutes to hours.", f"How many hours is {m} minutes?"),
        "", f"{m} minutes is {fmt(m / 60)} hours.")
for d in [2, 3, 7, 10]:
    add("unit_conversion", f"How many hours are in {d} days?", "", f"There are {d * 24} hours in {d} days.")

# 10. Arithmetic word problems (answers computed) -----------------------------
names = ["Sam", "Lina", "Omar", "Maya", "Leo", "Nora", "Karim", "Emma", "Yusuf", "Sara"]
items = ["apples", "books", "pencils", "stickers", "marbles", "cookies", "cards", "flowers"]
for i in range(32):
    n, it = random.choice(names), random.choice(items)
    kind = i % 4
    a, b = random.randint(5, 40), random.randint(2, 15)
    if kind == 0:
        add("arithmetic", f"{n} has {a} {it} and buys {b} more. How many {it} does {n} have now?", "",
            f"{n} has {a + b} {it} now.")
    elif kind == 1:
        a = max(a, b + 1)
        add("arithmetic", f"{n} had {a} {it} and gave away {b}. How many {it} are left?", "",
            f"{n} has {a - b} {it} left.")
    elif kind == 2:
        a, b = random.randint(2, 9), random.randint(2, 12)
        add("arithmetic", f"There are {a} boxes with {b} {it} in each box. How many {it} are there in total?", "",
            f"There are {a * b} {it} in total.")
    else:
        b = random.randint(2, 8)
        q = random.randint(2, 10)
        add("arithmetic", f"{n} shares {b * q} {it} equally among {b} friends. How many {it} does each friend get?", "",
            f"Each friend gets {q} {it}.")
for x, y in [(15, 27), (48, 36), (125, 75), (9, 13), (64, 18), (250, 125)]:
    add("arithmetic", pick(f"What is {x} plus {y}?", f"Calculate {x} + {y}."), "", f"{x} plus {y} equals {x + y}.")
for x, y in [(7, 8), (12, 12), (9, 6), (15, 4), (11, 11), (25, 4)]:
    add("arithmetic", pick(f"What is {x} times {y}?", f"Calculate {x} multiplied by {y}."), "", f"{x} times {y} equals {x * y}.")

# 11. Definitions ---------------------------------------------------------------
definitions = [
    ("photosynthesis", "Photosynthesis is the process by which plants use sunlight, water and carbon dioxide to make glucose and release oxygen."),
    ("democracy", "Democracy is a system of government in which citizens choose their leaders through free elections."),
    ("gravity", "Gravity is the force that attracts objects with mass toward each other."),
    ("algorithm", "An algorithm is a step-by-step set of instructions for solving a problem or completing a task."),
    ("ecosystem", "An ecosystem is a community of living organisms interacting with each other and their physical environment."),
    ("inflation", "Inflation is the general rise in prices over time, which reduces the purchasing power of money."),
    ("metaphor", "A metaphor is a figure of speech that describes something by saying it is something else, such as 'time is a thief'."),
    ("evaporation", "Evaporation is the process in which a liquid turns into a gas, usually because of heat."),
    ("biodiversity", "Biodiversity is the variety of all living things in a particular area or on Earth."),
    ("vaccine", "A vaccine is a substance that trains the immune system to recognise and fight a specific disease."),
    ("atom", "An atom is the smallest unit of a chemical element, made of protons, neutrons and electrons."),
    ("climate", "Climate is the average weather conditions in a region over a long period of time."),
    ("noun", "A noun is a word that names a person, place, thing or idea."),
    ("verb", "A verb is a word that describes an action, state or occurrence."),
    ("adjective", "An adjective is a word that describes or modifies a noun."),
    ("continent", "A continent is one of the large landmasses of the Earth, such as Africa or Asia."),
    ("recycling", "Recycling is the process of turning waste materials into new products."),
    ("budget", "A budget is a plan that estimates income and expenses over a period of time."),
    ("habitat", "A habitat is the natural environment where a plant or animal lives."),
    ("internet", "The internet is a global network of computers that lets people share information and communicate."),
    ("neural network", "A neural network is a machine learning model made of layers of connected units that learn patterns from data."),
    ("molecule", "A molecule is a group of two or more atoms bonded together."),
    ("galaxy", "A galaxy is a huge system of stars, gas and dust held together by gravity."),
    ("empathy", "Empathy is the ability to understand and share the feelings of another person."),
    ("renewable energy", "Renewable energy is energy from sources that are naturally replenished, such as sunlight and wind."),
    ("friction", "Friction is the force that resists motion when two surfaces rub against each other."),
    ("simile", "A simile is a comparison using 'like' or 'as', such as 'as brave as a lion'."),
    ("mammal", "A mammal is a warm-blooded animal that has hair and feeds its young with milk."),
    ("volcano", "A volcano is an opening in the Earth's crust through which lava, ash and gases erupt."),
    ("economy", "An economy is the system by which a country produces, distributes and consumes goods and services."),
    ("hypothesis", "A hypothesis is a testable prediction or explanation that can be investigated through experiments."),
    ("erosion", "Erosion is the gradual wearing away of rock or soil by wind, water or ice."),
    ("password", "A password is a secret string of characters used to verify a user's identity."),
    ("tokenizer", "A tokenizer is a tool that splits text into smaller units called tokens for a language model to process."),
    ("fine-tuning", "Fine-tuning is the process of further training a pretrained model on a smaller, task-specific dataset."),
    ("migration", "Migration is the seasonal movement of animals from one region to another."),
    ("oxygen", "Oxygen is a colourless gas that humans and most animals need to breathe."),
    ("poetry", "Poetry is a form of writing that uses rhythm, imagery and carefully chosen words to express ideas and feelings."),
    ("satellite", "A satellite is an object that orbits a planet, such as the Moon or an artificial communications satellite."),
    ("glacier", "A glacier is a large, slow-moving mass of ice formed from compacted snow."),
]
for term, d in definitions:
    tmpl = pick("Define '{t}'.", "What is the meaning of '{t}'?", "Explain what '{t}' means in one sentence.",
                "Give a short definition of {t}.")
    add("definition", tmpl.format(t=term), "", d)

# 12. Translation ---------------------------------------------------------------
spanish = [("Good morning.", "Buenos días."), ("Thank you very much.", "Muchas gracias."),
           ("Where is the bathroom?", "¿Dónde está el baño?"), ("I like to read books.", "Me gusta leer libros."),
           ("The cat is black.", "El gato es negro."), ("How are you?", "¿Cómo estás?"),
           ("I am hungry.", "Tengo hambre."), ("The house is big.", "La casa es grande."),
           ("We are friends.", "Somos amigos."), ("See you tomorrow.", "Hasta mañana."),
           ("I love my family.", "Quiero a mi familia."), ("What time is it?", "¿Qué hora es?"),
           ("The water is cold.", "El agua está fría."), ("My name is Ana.", "Me llamo Ana."),
           ("I live in the city.", "Vivo en la ciudad."), ("Happy birthday!", "¡Feliz cumpleaños!"),
           ("The book is on the table.", "El libro está sobre la mesa."), ("I speak a little Spanish.", "Hablo un poco de español."),
           ("Good night.", "Buenas noches."), ("The sky is blue.", "El cielo es azul.")]
french = [("Good morning.", "Bonjour."), ("Thank you.", "Merci."), ("How are you?", "Comment allez-vous ?"),
          ("I am a student.", "Je suis étudiant."), ("The dog is small.", "Le chien est petit."),
          ("Where is the station?", "Où est la gare ?"), ("I like coffee.", "J'aime le café."),
          ("See you soon.", "À bientôt."), ("The car is red.", "La voiture est rouge."),
          ("I don't understand.", "Je ne comprends pas."), ("We are happy.", "Nous sommes heureux."),
          ("Good evening.", "Bonsoir."), ("What is your name?", "Comment vous appelez-vous ?"),
          ("I am tired.", "Je suis fatigué."), ("The bread is fresh.", "Le pain est frais."),
          ("Excuse me.", "Excusez-moi."), ("I live in Paris.", "J'habite à Paris."),
          ("The weather is nice.", "Il fait beau."), ("I have two sisters.", "J'ai deux sœurs."),
          ("Good luck!", "Bonne chance !")]
for en, es in spanish:
    add("translation", pick("Translate the following sentence into Spanish.", "Translate this into Spanish."), en, es)
for en, fr in french:
    add("translation", pick("Translate the following sentence into French.", "Translate this into French."), en, fr)

# 13. Formal rewriting ------------------------------------------------------------
formal = [
    ("Hey, can you send me the file?", "Could you please send me the file?"),
    ("I wanna quit this job.", "I would like to resign from this position."),
    ("Thanks a lot for the help!", "Thank you very much for your assistance."),
    ("The meeting got pushed to tomorrow.", "The meeting has been postponed until tomorrow."),
    ("Sorry, I can't make it.", "I apologise, but I will be unable to attend."),
    ("Gimme a call when you're free.", "Please call me when you are available."),
    ("This plan is kinda bad.", "This plan has some significant weaknesses."),
    ("We need the report ASAP.", "We require the report as soon as possible."),
    ("Can you fix this bug real quick?", "Could you please resolve this bug at your earliest convenience?"),
    ("I dunno the answer.", "I am not certain of the answer."),
    ("The boss is super mad.", "The manager is very displeased."),
    ("Let's grab lunch sometime.", "I would be pleased to have lunch with you at a convenient time."),
    ("Your idea is awesome!", "Your idea is excellent."),
    ("We got your email.", "We have received your email."),
    ("I'm gonna be late.", "I will be arriving late."),
    ("Send the stuff by Friday.", "Please send the materials by Friday."),
    ("The price is way too high.", "The price is considerably higher than expected."),
    ("Tell me if you need anything.", "Please let me know if you require any assistance."),
    ("We messed up the order.", "We made an error with your order."),
    ("Check out the attached doc.", "Please review the attached document."),
    ("I need a break.", "I would like to take a short break."),
    ("He's always late, it's annoying.", "His frequent lateness is a cause for concern."),
    ("No way we can finish today.", "It will not be possible to finish today."),
    ("Got any questions?", "Do you have any questions?"),
    ("That's not my problem.", "That matter falls outside my responsibilities."),
]
for inf, form in formal:
    add("formal_rewrite", pick("Rewrite the following sentence in a more formal tone.",
                               "Make this sentence more formal.", "Rephrase the text so it sounds professional."), inf, form)

# 14. Summaries -------------------------------------------------------------------
summaries = [
    ("The city council met on Monday to discuss the new park. After a long debate, members voted to approve the budget, and construction will start in the spring.",
     "The city council approved the budget for a new park, with construction starting in spring."),
    ("Maria studied every evening for a month before her driving test. On the day of the test she was nervous, but she passed on her first try.",
     "After a month of study, Maria passed her driving test on the first try."),
    ("Bees pollinate many of the crops that humans eat. Without them, foods such as apples, almonds and blueberries would become much harder to grow.",
     "Bees are essential pollinators for many food crops."),
    ("The company released a new phone this week. It has a larger screen and a better camera, but it is more expensive than last year's model.",
     "The company's new phone has a bigger screen and better camera but costs more."),
    ("Heavy rain fell throughout the night, causing the river to overflow. Several roads were closed and schools in the area were cancelled.",
     "Overnight rain flooded the river, closing roads and schools."),
    ("Regular exercise strengthens the heart, improves mood and helps people sleep better. Doctors recommend at least 150 minutes of moderate activity each week.",
     "Regular exercise benefits the heart, mood and sleep, and doctors recommend 150 minutes a week."),
    ("The football team trailed by two goals at half-time. In the second half they scored three times and won the championship.",
     "The football team came back from two goals down to win the championship."),
    ("A new library opened downtown with thousands of books, free computers and a children's reading room. It is open every day of the week.",
     "A new downtown library opened with books, computers and a children's room, open daily."),
    ("Scientists observed that the glacier has shrunk by thirty percent over the last fifty years. They believe rising temperatures are the main cause.",
     "The glacier has shrunk by thirty percent in fifty years, mainly due to rising temperatures."),
    ("Omar wanted to learn the guitar. He practised for twenty minutes every day, and after six months he played his first song at a family party.",
     "After six months of daily practice, Omar played his first guitar song at a family party."),
    ("The restaurant changed its menu to include more vegetarian dishes. Customers responded positively and sales increased by twenty percent.",
     "Adding vegetarian dishes to the menu raised the restaurant's sales by twenty percent."),
    ("Recycling paper saves trees, reduces energy use and cuts the amount of waste sent to landfills.",
     "Recycling paper saves trees and energy and reduces landfill waste."),
    ("The museum's new exhibition features ancient Egyptian artefacts, including jewellery, tools and a mummy. It runs until the end of the year.",
     "The museum is showing ancient Egyptian artefacts until the end of the year."),
    ("Due to a software update, the banking app was unavailable for three hours on Sunday. The bank apologised and said all services are now working.",
     "The banking app was down for three hours on Sunday because of an update but is now working."),
    ("Lina planted tomatoes, peppers and herbs in her garden. She watered them every morning, and by summer she had more vegetables than she could eat.",
     "Lina's well-watered garden produced more vegetables than she could eat."),
    ("Electric cars produce no exhaust emissions and are cheaper to run, but they can take longer to refuel than petrol cars.",
     "Electric cars are cleaner and cheaper to run but slower to recharge."),
    ("The school introduced a reading programme in which students read for fifteen minutes each morning. After one year, reading scores improved across all grades.",
     "A daily fifteen-minute reading programme improved reading scores in all grades."),
    ("The bridge was closed for repairs for six months. It reopened yesterday with a new bicycle lane and wider footpaths.",
     "After six months of repairs, the bridge reopened with a bike lane and wider footpaths."),
    ("Many people drink coffee in the morning because the caffeine helps them feel more alert. However, too much caffeine can cause anxiety and poor sleep.",
     "Coffee boosts alertness, but too much caffeine can cause anxiety and poor sleep."),
    ("The volunteers collected over two hundred bags of rubbish from the beach on Saturday. Local businesses donated food and drinks for the workers.",
     "Volunteers removed over two hundred bags of rubbish from the beach, supported by local businesses."),
]
for text, s in summaries:
    add("summary", pick("Summarize the following text in one sentence.", "Write a one-sentence summary of this passage.",
                        "Briefly summarize the text below."), text, s)

# 15. General knowledge and science ------------------------------------------
qa = [
    ("What is the largest planet in our solar system?", "The largest planet in our solar system is Jupiter."),
    ("What is the boiling point of water at sea level in Celsius?", "Water boils at 100 degrees Celsius at sea level."),
    ("How many continents are there?", "There are seven continents."),
    ("Who wrote 'Romeo and Juliet'?", "William Shakespeare wrote 'Romeo and Juliet'."),
    ("What gas do plants absorb from the air?", "Plants absorb carbon dioxide from the air."),
    ("What is the longest river in Africa?", "The Nile is the longest river in Africa."),
    ("How many legs does a spider have?", "A spider has eight legs."),
    ("What is the freezing point of water in Fahrenheit?", "Water freezes at 32 degrees Fahrenheit."),
    ("Which planet is known as the Red Planet?", "Mars is known as the Red Planet."),
    ("What is the hardest natural substance?", "Diamond is the hardest natural substance."),
    ("How many days are in a leap year?", "A leap year has 366 days."),
    ("What organ pumps blood through the body?", "The heart pumps blood through the body."),
    ("Who painted the Mona Lisa?", "Leonardo da Vinci painted the Mona Lisa."),
    ("What is the largest ocean on Earth?", "The Pacific Ocean is the largest ocean on Earth."),
    ("What is the closest star to Earth?", "The Sun is the closest star to Earth."),
    ("How many bones are in the adult human body?", "The adult human body has 206 bones."),
    ("What is the main language spoken in Brazil?", "The main language spoken in Brazil is Portuguese."),
    ("What is the tallest mountain in the world?", "Mount Everest is the tallest mountain in the world."),
    ("What do bees make?", "Bees make honey and beeswax."),
    ("What is the largest mammal?", "The blue whale is the largest mammal."),
    ("Which instrument has 88 keys?", "The piano has 88 keys."),
    ("What is the square root of 81?", "The square root of 81 is 9."),
    ("How many minutes are in an hour?", "There are 60 minutes in an hour."),
    ("What is the chemical formula for water?", "The chemical formula for water is H2O."),
    ("What force keeps the planets in orbit around the Sun?", "Gravity keeps the planets in orbit around the Sun."),
    ("Who developed the theory of relativity?", "Albert Einstein developed the theory of relativity."),
    ("What is the largest desert in the world?", "The largest desert in the world is the Antarctic Desert; the largest hot desert is the Sahara."),
    ("How many sides does a hexagon have?", "A hexagon has six sides."),
    ("Which part of the plant conducts photosynthesis?", "The leaves conduct most of a plant's photosynthesis."),
    ("What is the currency of Japan?", "The currency of Japan is the yen."),
    ("What is the smallest prime number?", "The smallest prime number is 2."),
    ("How many players are on a football (soccer) team on the field?", "A football team has eleven players on the field."),
    ("Which vitamin does the body make from sunlight?", "The body makes vitamin D from sunlight."),
    ("What is the speed of light approximately?", "The speed of light is approximately 300,000 kilometers per second."),
    ("Who was the first person to walk on the Moon?", "Neil Armstrong was the first person to walk on the Moon."),
    ("What are the three states of matter?", "The three common states of matter are solid, liquid and gas."),
    ("How many hours are in a day?", "There are 24 hours in a day."),
    ("What is the primary source of energy for the Earth?", "The Sun is the primary source of energy for the Earth."),
    ("What is the largest organ of the human body?", "The skin is the largest organ of the human body."),
    ("Which animal is known as the King of the Jungle?", "The lion is known as the King of the Jungle."),
    ("What does a thermometer measure?", "A thermometer measures temperature."),
    ("What is the opposite of north?", "The opposite of north is south."),
    ("How many colors are in a rainbow?", "A rainbow has seven colors."),
    ("What is the main ingredient in guacamole?", "The main ingredient in guacamole is avocado."),
    ("What is the process of a caterpillar turning into a butterfly called?", "It is called metamorphosis."),
    ("What does DNA stand for?", "DNA stands for deoxyribonucleic acid."),
    ("What is the capital letter form of the Greek letter pi?", "The capital form of pi is Π."),
    ("Which programming language is known for its use in data science and its simple syntax?", "Python is widely used in data science and is known for its simple syntax."),
    ("What does CPU stand for?", "CPU stands for central processing unit."),
    ("What is the largest country by area?", "Russia is the largest country by area."),
    ("How many weeks are in a year?", "There are 52 weeks in a year."),
    ("What do you call a baby cat?", "A baby cat is called a kitten."),
    ("What do you call a baby dog?", "A baby dog is called a puppy."),
    ("What is the main gas in the Earth's atmosphere?", "Nitrogen is the main gas in the Earth's atmosphere."),
    ("Which blood cells fight infection?", "White blood cells fight infection."),
    ("What is the sum of the angles in a triangle?", "The angles in a triangle add up to 180 degrees."),
    ("What is the plural of 'information'?", "'Information' is uncountable and has no plural form."),
    ("Who invented the telephone?", "Alexander Graham Bell is credited with inventing the telephone."),
    ("What is the fastest land animal?", "The cheetah is the fastest land animal."),
    ("What layer of the atmosphere protects us from ultraviolet rays?", "The ozone layer protects us from ultraviolet rays."),
]
for q, a in qa:
    add("general_qa", q, "", a)

# 16. Categorisation -------------------------------------------------------------
cats = [("apple", "a fruit"), ("carrot", "a vegetable"), ("eagle", "a bird"), ("salmon", "a fish"),
        ("oak", "a tree"), ("rose", "a flower"), ("banana", "a fruit"), ("broccoli", "a vegetable"),
        ("shark", "a fish"), ("parrot", "a bird"), ("tulip", "a flower"), ("pine", "a tree"),
        ("mango", "a fruit"), ("spinach", "a vegetable"), ("penguin", "a bird"), ("tuna", "a fish"),
        ("lizard", "a reptile"), ("frog", "an amphibian"), ("dolphin", "a mammal"), ("whale", "a mammal"),
        ("snake", "a reptile"), ("bat", "a mammal"), ("ant", "an insect"), ("butterfly", "an insect"),
        ("iron", "a metal"), ("gold", "a metal"), ("granite", "a rock"), ("violin", "a musical instrument"),
        ("trumpet", "a musical instrument"), ("hammer", "a tool")]
for w, c in cats:
    tmpl = pick("Classify the following item into its category.", "What kind of thing is the following?",
                "Categorize this word.")
    add("categorize", tmpl, w, f"{w.capitalize()} is {c}.")

# 17. Sentences using a word ------------------------------------------------------
sentences = [("happy", "She was happy to see her grandmother again."),
             ("ocean", "We swam in the warm ocean during our holiday."),
             ("courage", "It took courage to speak in front of the whole school."),
             ("library", "I borrowed three novels from the library."),
             ("quickly", "He quickly finished his breakfast and ran to the bus."),
             ("discover", "Scientists hope to discover new planets with the telescope."),
             ("gentle", "The nurse was gentle with the frightened child."),
             ("mountain", "They climbed the mountain to watch the sunrise."),
             ("curious", "The curious kitten explored every corner of the house."),
             ("celebrate", "We will celebrate her graduation with a dinner."),
             ("rainbow", "A bright rainbow appeared after the storm."),
             ("patient", "Good teachers are patient with their students."),
             ("journey", "The journey from Beirut to Paris took five hours."),
             ("whisper", "She leaned over to whisper a secret to her friend."),
             ("ancient", "The ancient castle stood on top of the hill."),
             ("delicious", "My father made a delicious soup for dinner."),
             ("electricity", "The storm cut off the electricity for the whole town."),
             ("friendship", "Their friendship lasted for more than forty years."),
             ("improve", "Reading every day can improve your vocabulary."),
             ("puzzle", "The children solved the puzzle in ten minutes.")]
for w, s in sentences:
    add("use_in_sentence", pick(f"Write a sentence using the word '{w}'.", f"Use the word '{w}' in a sentence.",
                                f"Create an example sentence containing '{w}'."), "", s)

# 18. Rhymes ------------------------------------------------------------------------
rhymes = [("cat", "hat"), ("light", "night"), ("tree", "bee"), ("book", "cook"), ("rain", "train"),
          ("star", "car"), ("cake", "lake"), ("moon", "spoon"), ("sing", "ring"), ("blue", "shoe"),
          ("fun", "sun"), ("bear", "chair"), ("house", "mouse"), ("goat", "boat"), ("bell", "shell"),
          ("dog", "frog"), ("red", "bed"), ("fly", "sky"), ("pen", "ten"), ("go", "snow")]
for w, r in rhymes:
    add("rhyme", pick(f"Give a word that rhymes with '{w}'.", f"What rhymes with '{w}'?", f"Find a rhyme for '{w}'."),
        "", f"A word that rhymes with '{w}' is '{r}'.")

# 19. Chemical symbols --------------------------------------------------------------
elements = [("hydrogen", "H"), ("helium", "He"), ("carbon", "C"), ("nitrogen", "N"), ("oxygen", "O"),
            ("sodium", "Na"), ("magnesium", "Mg"), ("aluminium", "Al"), ("silicon", "Si"), ("phosphorus", "P"),
            ("sulfur", "S"), ("chlorine", "Cl"), ("potassium", "K"), ("calcium", "Ca"), ("iron", "Fe"),
            ("copper", "Cu"), ("zinc", "Zn"), ("silver", "Ag"), ("gold", "Au"), ("mercury", "Hg"),
            ("lead", "Pb"), ("tin", "Sn"), ("uranium", "U"), ("neon", "Ne"), ("fluorine", "F"),
            ("iodine", "I"), ("nickel", "Ni"), ("platinum", "Pt"), ("lithium", "Li"), ("argon", "Ar")]
for e, s in elements:
    add("chemical_symbol", pick(f"What is the chemical symbol for {e}?", f"Give the chemical symbol of {e}.",
                                f"Which symbol represents {e} on the periodic table?"), "",
        f"The chemical symbol for {e} is {s}.")

# 20. Statement -> question ---------------------------------------------------------
questions = [("The store closes at nine.", "Does the store close at nine?"),
             ("She is a doctor.", "Is she a doctor?"),
             ("They live in London.", "Do they live in London?"),
             ("He can swim very well.", "Can he swim very well?"),
             ("The train has left.", "Has the train left?"),
             ("You finished your homework.", "Did you finish your homework?"),
             ("It will rain tomorrow.", "Will it rain tomorrow?"),
             ("The children are asleep.", "Are the children asleep?"),
             ("We should leave early.", "Should we leave early?"),
             ("The movie was good.", "Was the movie good?"),
             ("He plays the guitar.", "Does he play the guitar?"),
             ("They were at the party.", "Were they at the party?"),
             ("She has visited Japan.", "Has she visited Japan?"),
             ("The meeting starts at ten.", "Does the meeting start at ten?"),
             ("You like chocolate.", "Do you like chocolate?"),
             ("The window is open.", "Is the window open?"),
             ("He went to the gym.", "Did he go to the gym?"),
             ("They could hear the music.", "Could they hear the music?"),
             ("The dog is hungry.", "Is the dog hungry?"),
             ("She speaks three languages.", "Does she speak three languages?")]
for s, q in questions:
    add("make_question", pick("Convert the following statement into a yes/no question.",
                              "Turn this sentence into a question.", "Rewrite the statement as a question."), s, q)

# ---------------------------------------------------------------------------------
random.shuffle(records)
out = Path(__file__).parent / "data" / "instruction_data.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(records)} examples to {out}")
