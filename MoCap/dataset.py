"""PyTorch Dataset over MoVi AMASS .mat files (e.g. F_amass_Subject_1.mat)."""
import torch
from torch.utils.data import Dataset

from utils import mat2dict


class MoViAMASS(Dataset):
    """One item per motion: joint locations (frames, 52, 3), joint exp-maps (frames, 156),
    root translation (frames, 3), the subject id and the motion description.

    Motions have different lengths, so use batch_size=1 or a custom collate_fn.
    """

    # shortcut: loads every motion into memory up front, switch to lazy per-file loading if RAM runs out.
    def __init__(self, mat_files):
        self.motions = []
        for f in mat_files:
            subject = mat2dict(f)
            # mat2dict names motions move_0, move_1, ... (just "move" if there is only one)
            moves = sorted((k for k in subject if k.startswith("move")), key=lambda k: int(k.split("_")[-1]) if "_" in k else 0)
            for k in moves:
                m = subject[k]
                self.motions.append(
                    {
                        "jointsLocation": torch.as_tensor(m["jointsLocation_amass"], dtype=torch.float32),
                        "jointsExpMaps": torch.as_tensor(m["jointsExpMaps_amass"], dtype=torch.float32),
                        "rootTranslation": torch.as_tensor(m["RootTranslation_amass"], dtype=torch.float32),
                        "subject": subject["id"],
                        "description": m["description"],
                    }
                )

    def __len__(self):
        return len(self.motions)

    def __getitem__(self, idx):
        return self.motions[idx]
