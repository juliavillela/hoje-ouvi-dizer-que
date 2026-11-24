from auto.paths import paths


class Validation:
    def __init__(self, category:str):
        self.category = category
        self.paths = paths
        self.problems = []

    def run(self) -> list:
        self.validate()
        self.print_results()

        return self.problems
    
    def validate(self):
        pass

    def update_pending(self):
        pass

    def print_results(self):
        """
        Imprime resultados no terminal
        """
        print("----------")
        print(f"Verificação concluída: {self.category}")
        print(f"Problemas encontrados: {len(self.problems)}")
        print()
        for problem in self.problems:
            print(problem)
        
        print()
