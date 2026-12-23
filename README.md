# Οδηγίες κατασκευής · IT Experts

Ένα εργαλείο (skill) για το Claude Code, που φτιάχνει οδηγίες κατασκευής για μοντέλα LEGO και ρομπότ. Του δίνεις τις φωτογραφίες ή ένα βίντεο της κατασκευής, και φτιάχνει ένα βιβλιαράκι A4: εξώφυλλο, μία σελίδα για κάθε βήμα με τα κομμάτια και τη σύνδεσή τους, και το έτοιμο ρομπότ στο τέλος.

*In English: a Claude Code skill that turns photos or a video of a LEGO or robot build into printable building instructions. The pages are in Greek and carry the IT Experts logo.*

## Τι χρειάζεσαι

- Την εφαρμογή Claude στον υπολογιστή, στην καρτέλα **Code**. Το εργαλείο έχει δοκιμαστεί σε Windows.
- [Git](https://git-scm.com/downloads) και [Python](https://www.python.org/downloads/) 3.10 ή νεότερη. Στην εγκατάσταση της Python τσέκαρε το «Add python.exe to PATH».
- Microsoft Edge ή Google Chrome.
- Μόνο για βίντεο που έφτιαξε κάποιος άλλος: το δωρεάν [BrickLink Studio](https://www.bricklink.com/v3/studio/download.page).

Ό,τι άλλο λείπει, το βρίσκει το ίδιο το εργαλείο την πρώτη φορά και σε ρωτάει πριν το εγκαταστήσει.

## Εγκατάσταση (μία φορά)

Άνοιξε νέα συνομιλία στην καρτέλα **Code** και στείλε αυτό το μήνυμα:

```text
Εγκατέστησε το plugin building-instructions από το GitHub repository dkasnesis/building-instructions, για όλα τα projects μου:
1. Τρέξε: claude plugin marketplace add dkasnesis/building-instructions
2. Τρέξε: claude plugin install building-instructions@it-experts
   (Αν δεν υπάρχει η εντολή claude, χρησιμοποίησε το πρόγραμμα που δείχνει η μεταβλητή CLAUDE_CODE_EXECPATH.)
3. Στο αρχείο .claude/settings.json του φακέλου χρήστη μου, βάλε "autoUpdate": true στο extraKnownMarketplaces → it-experts, δίπλα στο "source". Μην αλλάξεις τίποτα άλλο.
4. Αν υπάρχει παλιό αντίγραφο στον φάκελο .claude/skills/building-instructions του χρήστη μου, ρώτησέ με αν θα το σβήσεις.
```

Μετά κλείσε το Claude τελείως και άνοιξέ το ξανά.

## Χρήση

Σε νέα συνομιλία στην καρτέλα **Code** γράψε:

> φτιάξε οδηγίες κατασκευής

Το εργαλείο:

1. ρωτάει αν θα δουλέψει από φωτογραφίες ή από βίντεο,
2. ανοίγει ένα παράθυρο για να διαλέξεις τον φάκελο,
3. ρωτάει το χρώμα του εξωφύλλου,
4. δείχνει πρώτα μια προεπισκόπηση, για να διορθώσεις ό,τι χρειάζεται,
5. φτιάχνει το PDF αφού συμφωνήσεις, και ρωτάει πού να αποθηκευτεί.

**Για καλό αποτέλεσμα:** φωτογράφισε πρώτα τα κομμάτια κάθε βήματος και αμέσως μετά το μοντέλο με τα κομμάτια πάνω του. Κράτα απλό, ανοιχτόχρωμο φόντο και όλο το μοντέλο μέσα στη φωτογραφία.

## Ενημερώσεις

Με το βήμα 3 της εγκατάστασης, οι νέες εκδόσεις κατεβαίνουν μόνες τους λίγη ώρα αφού ξεκινήσεις μια συνομιλία. Ισχύουν από την επόμενη φορά που θα ανοίξεις το Claude.

Αν θέλεις τη νέα έκδοση αμέσως, στείλε αυτό στο Claude και μετά άνοιξε νέα συνομιλία:

```text
Ενημέρωσε το plugin μου. Τρέξε: claude plugin update building-instructions@it-experts
(Αν δεν υπάρχει η εντολή claude, χρησιμοποίησε το πρόγραμμα που δείχνει η μεταβλητή CLAUDE_CODE_EXECPATH.)
```

## Δικαιώματα

© IT Experts. Το λογότυπο ανήκει στην IT Experts. Τα παραδείγματα στο `references/examples` είναι μοντέλα των [meihybricks](https://www.youtube.com/watch?v=SQPnVykLtog) και [Roboinstruction](https://www.youtube.com/watch?v=p1PSHe5LNCw), σχεδιασμένα από την αρχή. Η LEGO® δεν σχετίζεται με αυτό το εργαλείο.
