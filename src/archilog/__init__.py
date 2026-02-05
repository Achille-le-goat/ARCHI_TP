import click
import uuid
import sqlite3

from dataclasses import dataclass

db=sqlite3.connect("cagnottes.db")
db.execute("CREATE TABLE IF NOT EXISTS cagnottes(nom,montant)")

db.execute("CREATE TABLE IF NOT EXISTS depenses(nom_participant,montant_depense,date_du_paiment,nom_cagnotte)")


@dataclass
class Item:
    id: uuid.UUID
    name: str


@click.group()
def cli():
    pass
@cli.command()
def afficher():
    print(db.execute("SELECT * FROM cagnottes").fetchall())
    print(db.execute("SELECT * FROM depenses").fetchall())


@cli.command()
def suprimerContenue():
    db.execute("DELETE FROM cagnottes")
    db.commit()
    db.execute("DELETE FROM depenses")
    db.commit()






@cli.command()
@click.option("-n", "--nom_de_la_cagnotte", prompt="nom_de_la_cagnotte", help="le nom de la cagnotte")
def creerCagnotte(nom_de_la_cagnotte: str):
    db.execute("INSERT INTO cagnottes(nom,montant) VALUES(?,0)",(nom_de_la_cagnotte,))
    db.commit()




@cli.command()
@click.option("-n", "--nom_de_la_cagnotte", prompt="nom_de_la_cagnotte", help="le nom de la cagnotte")
def supprimerCagnotte(nom_de_la_cagnotte: str):
    db.execute("DELETE FROM cagnottes WHERE nom = ?",(nom_de_la_cagnotte,))
    db.execute("DELETE FROM depenses WHERE nom_cagnotte=?",(nom_de_la_cagnotte,))
    db.commit()



@cli.command()
@click.option("--nom_de_la_cagnotte", prompt="nom_de_la_cagnotte", help="nom_de_la_cagnotte")
@click.option("--argent_depenser", prompt="argent_depenser", help="argent_depenser")
@click.option("--nom_du_participant", prompt="nom_du_participant", help="nom_du_participant")

def ajoutDepense(nom_de_la_cagnotte: str,argent_depenser: int,nom_du_participant: str):
    if (len(db.execute("SELECT * FROM depenses WHERE nom_participant=? and nom_cagnotte=?",
                   (nom_du_participant, nom_de_la_cagnotte)).fetchall())==1):
        db.execute("UPDATE depenses SET montant_depense=montant_depense+? WHERE nom_participant=? and nom_cagnotte=?",(argent_depenser,nom_du_participant,nom_de_la_cagnotte))
        db.execute("UPDATE cagnottes SET montant=montant+? and date_du_paiment=CURRENT_DATE where nom = ?", (argent_depenser, nom_de_la_cagnotte))
        db.commit()
    else:
        db.execute("INSERT INTO depenses VALUES(?,?,CURRENT_DATE,?)",(nom_du_participant,argent_depenser,nom_de_la_cagnotte))
        db.commit()
        db.execute("UPDATE cagnottes SET montant=montant+? where nom = ?",(argent_depenser,nom_de_la_cagnotte))
        db.commit()



@cli.command()
@click.option("--nom_de_la_cagnotte", prompt="nom_de_la_cagnotte", help="nom_de_la_cagnotte")
@click.option("--nom_du_participant", prompt="nom_du_participant", help="nom_du_participant")
def supprimerDepense(nom_de_la_cagnotte: str,nom_du_participant: str):
    montant = db.execute("SELECT montant_depense from depenses where nom_cagnotte=? and nom_participant=?",
                         (nom_de_la_cagnotte, nom_du_participant)).fetchone()
    db.execute("DELETE FROM depenses where nom_participant = ? and nom_cagnotte=?",(nom_du_participant,nom_de_la_cagnotte))
    db.execute("UPDATE cagnottes SET montant=montant-? where nom = ?",(montant[0],nom_de_la_cagnotte))
    db.commit()

@cli.command()
@click.option("--nom_de_la_cagnotte", prompt="nom_de_la_cagnotte", help="nom_de_la_cagnotte")
def calculargent(nom_de_la_cagnotte: str):
    total=db.execute("SELECT montant FROM cagnottes WHERE nom=?",(nom_de_la_cagnotte,)).fetchone()
    nbr_personne=len(db.execute("SELECT * FROM depenses WHERE nom_cagnotte=?",(nom_de_la_cagnotte,)).fetchall())
    total_par_personne= total[0] / nbr_personne
    result=repartitionDesPersonnes(nom_de_la_cagnotte,total_par_personne)
    dict_gagnant=result[0]
    dict_perdant=result[1]
    for personneEndette in dict_perdant.keys():
        for personneRiche in dict_gagnant.keys():
            if dict_perdant[personneEndette]<0 and dict_gagnant[personneRiche]!=0:
                calcul=dict_perdant[personneEndette]+dict_gagnant[personneRiche]
                if calcul>0:
                    print(personneEndette+" doit "+str(abs(dict_perdant[personneEndette]))+" à "+personneRiche )
                    dict_gagnant[personneRiche] = calcul
                    dict_perdant[personneEndette] = 0
                else:
                    print(personneEndette+" doit "+str(dict_gagnant[personneRiche])+" à "+personneRiche)
                    dict_gagnant[personneRiche]=0
                    dict_perdant[personneEndette]=calcul


def repartitionDesPersonnes(nom_de_la_cagnotte,total_par_personne):
    dict_gagnant = {}
    dict_perdant = {}
    personneList = db.execute("SELECT * FROM depenses WHERE nom_cagnotte=?", (nom_de_la_cagnotte,)).fetchall()
    for personne in personneList:
        credit = float(personne[1]) - total_par_personne
        if credit > 0:
            dict_gagnant[personne[0]] = credit
        elif credit < 0:
            dict_perdant[personne[0]] = credit
    return dict_gagnant,dict_perdant


