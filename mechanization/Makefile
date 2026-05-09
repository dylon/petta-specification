ROCQ_FILES := Terms.v Spaces.v Effects.v Observations.v HostTerms.v WAMState.v DynamicDB.v PrologGoals.v Transactions.v Concurrency.v JanusModel.v Translation.v Builtins.v Bisimilarity.v
ROCQ_OBJECTS := $(ROCQ_FILES:.v=.vo)

.PHONY: all clean

all: $(ROCQ_OBJECTS)

%.vo: %.v
	coqc -Q . PeTTaSpec $<

Spaces.vo: Terms.vo
Observations.vo: Terms.vo Effects.vo
HostTerms.vo: Terms.vo
WAMState.vo: Terms.vo Effects.vo
DynamicDB.vo: WAMState.vo Effects.vo
PrologGoals.vo: Terms.vo WAMState.vo Effects.vo DynamicDB.vo
Transactions.vo: WAMState.vo PrologGoals.vo
Concurrency.vo: Terms.vo
JanusModel.vo: Terms.vo Effects.vo
Translation.vo: Terms.vo PrologGoals.vo WAMState.vo Effects.vo
Builtins.vo: Effects.vo
Bisimilarity.vo: Observations.vo Effects.vo

clean:
	rm -f *.vo *.vos *.vok *.glob .*.aux
